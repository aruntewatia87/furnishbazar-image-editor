import { useEffect, useMemo, useState } from 'react'
import {
  getJob,
  getModels,
  getTemplates,
  saveTemplate,
  startGenerateBatch,
  startGenerateSingle,
  uploadBatch,
  uploadSingle,
} from './api/client'
import BatchGallery from './components/BatchGallery'
import BatchUploader from './components/BatchUploader'
import Gallery from './components/Gallery'
import ImageUploader from './components/ImageUploader'
import ModelSelector from './components/ModelSelector'
import PromptBuilder from './components/PromptBuilder'
import TemplateSelector from './components/TemplateSelector'
import type { GeneratedImage, ModelInfo, PromptSections, PromptTemplateMap } from './types'

const emptyPrompt: PromptSections = {
  role: '',
  product_lock: '',
  image_requirements: '',
  positive_prompts: [],
  negative_prompts: [],
  output_format: '',
}

function clonePromptSections(source: PromptSections): PromptSections {
  return {
    ...source,
    positive_prompts: [...source.positive_prompts],
    negative_prompts: [...source.negative_prompts],
  }
}

function resolveImageCountFromOutputFormat(outputFormat: string): number {
  const patterns = [/exactly\s+(\d+)\s+images?/i, /generate\s+(\d+)\s+images?/i]
  for (const pattern of patterns) {
    const match = outputFormat.match(pattern)
    if (match?.[1]) {
      const value = Number.parseInt(match[1], 10)
      if (!Number.isNaN(value)) {
        return Math.min(12, Math.max(1, value))
      }
    }
  }
  return 6
}

function App() {
  const activeJobStorageKey = 'furniture-ai-active-job'
  const [mode, setMode] = useState<'single' | 'batch'>('single')
  const [models, setModels] = useState<ModelInfo[]>([])
  const [templates, setTemplates] = useState<PromptTemplateMap>({})
  const [selectedModel, setSelectedModel] = useState('')
  const [selectedTemplate, setSelectedTemplate] = useState('')
  const [promptSections, setPromptSections] = useState<PromptSections>(emptyPrompt)

  const [singleFile, setSingleFile] = useState<File | null>(null)
  const [singleUploadedPath, setSingleUploadedPath] = useState('')
  const [singlePreviewUrl, setSinglePreviewUrl] = useState('')
  const [singleImages, setSingleImages] = useState<GeneratedImage[]>([])

  const [batchFiles, setBatchFiles] = useState<File[]>([])
  const [batchUploadedPaths, setBatchUploadedPaths] = useState<string[]>([])
  const [batchResults, setBatchResults] = useState<
    { source_image: string; source_url: string; generated: GeneratedImage[] }[]
  >([])

  const [loading, setLoading] = useState(false)
  const [statusMessage, setStatusMessage] = useState('')
  const [error, setError] = useState('')

  const pollJobUntilDone = async (jobId: string) => {
    let finished = false

    while (!finished) {
      const job = await getJob(jobId)
      const progressMessage = job.progress?.message ?? 'Waiting for response...'
      const current = job.progress?.current ?? 0
      const total = job.progress?.total ?? 0
      const suffix = total > 0 ? ` (${current}/${total})` : ''
      setStatusMessage(`${progressMessage}${suffix}`)

      if (job.status === 'completed') {
        if (job.job_type === 'single' && job.result?.images) {
          setSingleImages(job.result.images)
        }
        if (job.job_type === 'batch' && job.result?.results) {
          setBatchResults(job.result.results)
        }
        localStorage.removeItem(activeJobStorageKey)
        setLoading(false)
        setStatusMessage('')
        finished = true
        break
      }

      if (job.status === 'failed') {
        localStorage.removeItem(activeJobStorageKey)
        setLoading(false)
        setStatusMessage('')
        setError(job.error || 'Generation failed')
        finished = true
        break
      }

      await new Promise((resolve) => setTimeout(resolve, 2000))
    }
  }

  useEffect(() => {
    const initialize = async () => {
      try {
        const [modelsData, templatesData] = await Promise.all([getModels(), getTemplates()])
        setModels(modelsData)
        setTemplates(templatesData)

        const firstModel = modelsData[0]?.name ?? ''
        setSelectedModel(firstModel)

        const firstTemplate = Object.keys(templatesData)[0] ?? ''
        if (firstTemplate) {
          setSelectedTemplate(firstTemplate)
          setPromptSections(clonePromptSections(templatesData[firstTemplate]))
        }
      } catch (err) {
        setError((err as Error).message)
      }

      const activeJobId = localStorage.getItem(activeJobStorageKey)
      if (activeJobId) {
        setLoading(true)
        setStatusMessage('Resuming previous generation job...')
        try {
          await pollJobUntilDone(activeJobId)
        } catch (err) {
          setLoading(false)
          setStatusMessage('')
          localStorage.removeItem(activeJobStorageKey)
          setError((err as Error).message)
        }
      }
    }

    initialize()
  }, [])

  const canGenerateSingle = useMemo(() => !!selectedModel && !!singleUploadedPath, [selectedModel, singleUploadedPath])
  const canGenerateBatch = useMemo(
    () => !!selectedModel && batchUploadedPaths.length > 0,
    [selectedModel, batchUploadedPaths.length],
  )

  const onTemplateChange = (templateName: string) => {
    setSelectedTemplate(templateName)
    if (templates[templateName]) {
      setPromptSections(clonePromptSections(templates[templateName]))
    }
  }

  const onSaveTemplate = async (templateName: string) => {
    try {
      await saveTemplate(templateName, promptSections)
      const updatedTemplates = await getTemplates()
      setTemplates(updatedTemplates)
      setSelectedTemplate(templateName)
      if (updatedTemplates[templateName]) {
        setPromptSections(clonePromptSections(updatedTemplates[templateName]))
      }
    } catch (err) {
      setError((err as Error).message)
    }
  }

  const handleSingleUpload = async () => {
    if (!singleFile) return
    setLoading(true)
    setStatusMessage('Uploading image...')
    setError('')
    try {
      const uploaded = await uploadSingle(singleFile)
      setSingleUploadedPath(uploaded.path)
      setSinglePreviewUrl(uploaded.url)
    } catch (err) {
      setError((err as Error).message)
    } finally {
      setLoading(false)
      setStatusMessage('')
    }
  }

  const handleGenerateSingle = async () => {
    if (!canGenerateSingle) return
    setLoading(true)
    setStatusMessage('Starting generation job...')
    setError('')
    try {
      const imageCount = resolveImageCountFromOutputFormat(promptSections.output_format)
      const job = await startGenerateSingle({
        model: selectedModel,
        prompt_sections: promptSections,
        image_path: singleUploadedPath,
        image_count: imageCount,
      })
      localStorage.setItem(activeJobStorageKey, job.job_id)
      await pollJobUntilDone(job.job_id)
    } catch (err) {
      localStorage.removeItem(activeJobStorageKey)
      setError((err as Error).message)
      setLoading(false)
      setStatusMessage('')
    }
  }

  const handleBatchUpload = async () => {
    if (batchFiles.length === 0) return
    setLoading(true)
    setStatusMessage('Uploading batch images...')
    setError('')
    try {
      const uploaded = await uploadBatch(batchFiles)
      setBatchUploadedPaths(uploaded.images.map((image) => image.path))
    } catch (err) {
      setError((err as Error).message)
    } finally {
      setLoading(false)
      setStatusMessage('')
    }
  }

  const handleGenerateBatch = async () => {
    if (!canGenerateBatch) return
    setLoading(true)
    setStatusMessage('Starting batch generation job...')
    setError('')
    try {
      const imageCount = resolveImageCountFromOutputFormat(promptSections.output_format)
      const job = await startGenerateBatch({
        model: selectedModel,
        prompt_sections: promptSections,
        images: batchUploadedPaths,
        image_count: imageCount,
      })
      localStorage.setItem(activeJobStorageKey, job.job_id)
      await pollJobUntilDone(job.job_id)
    } catch (err) {
      localStorage.removeItem(activeJobStorageKey)
      setError((err as Error).message)
      setLoading(false)
      setStatusMessage('')
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-100 to-slate-200 p-4 md:p-8">
      <div className="mx-auto max-w-7xl space-y-5">
        <div className="panel">
          <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
            <div>
              <h1 className="text-2xl font-bold tracking-tight text-slate-900 md:text-3xl">Furniture AI Catalog Generator</h1>
              <p className="mt-1 text-sm text-slate-600">Create production-ready furniture product visuals with structured prompts.</p>
            </div>

            <div className="inline-flex rounded-xl border border-slate-200 bg-slate-50 p-1">
              <button
                onClick={() => setMode('single')}
                className={`btn px-4 py-2 ${
                  mode === 'single' ? 'bg-slate-900 text-white' : 'text-slate-700 hover:bg-white'
                }`}
              >
                Single Mode
              </button>
              <button
                onClick={() => setMode('batch')}
                className={`btn px-4 py-2 ${
                  mode === 'batch' ? 'bg-slate-900 text-white' : 'text-slate-700 hover:bg-white'
                }`}
              >
                Batch Mode
              </button>
            </div>
          </div>
        </div>

        {error && <p className="rounded-xl border border-red-200 bg-red-50 p-3 text-sm text-red-700">{error}</p>}
        {statusMessage && (
          <div className="flex items-center gap-3 rounded-xl border border-amber-200 bg-amber-50 p-3 text-sm text-amber-800">
            <span className="inline-block h-2 w-2 animate-pulse rounded-full bg-amber-500" />
            <span>{statusMessage}</span>
          </div>
        )}

        <ModelSelector models={models} selectedModel={selectedModel} onChange={setSelectedModel} />
        <TemplateSelector
          templates={templates}
          selectedTemplate={selectedTemplate}
          onSelectTemplate={onTemplateChange}
          onSaveTemplate={onSaveTemplate}
        />
        <PromptBuilder sections={promptSections} onChange={setPromptSections} />

        {mode === 'single' ? (
          <>
            <ImageUploader onSelect={setSingleFile} previewUrl={singlePreviewUrl} />
            <div className="panel flex flex-wrap gap-2">
              <button
                onClick={handleSingleUpload}
                disabled={!singleFile || loading}
                className="btn-primary"
              >
                Upload Image
              </button>
              <button
                onClick={handleGenerateSingle}
                disabled={!canGenerateSingle || loading}
                className="btn-accent"
              >
                Generate Images
              </button>
            </div>
            {singleImages.length > 0 && <Gallery images={singleImages} />}
          </>
        ) : (
          <>
            <BatchUploader onSelect={setBatchFiles} selectedFiles={batchFiles} />
            <div className="panel flex flex-wrap gap-2">
              <button
                onClick={handleBatchUpload}
                disabled={batchFiles.length === 0 || loading}
                className="btn-primary"
              >
                Upload Batch
              </button>
              <button
                onClick={handleGenerateBatch}
                disabled={!canGenerateBatch || loading}
                className="btn-accent"
              >
                Generate Images
              </button>
            </div>
            {batchResults.length > 0 && <BatchGallery results={batchResults} />}
          </>
        )}
      </div>
    </div>
  )
}

export default App
