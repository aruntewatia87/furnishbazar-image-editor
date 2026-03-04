import type { GeneratedImage, ModelInfo, PromptSections, PromptTemplateMap } from '../types'

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000'

function toAbsoluteUrl(url: string): string {
  if (url.startsWith('http://') || url.startsWith('https://')) {
    return url
  }
  return `${API_BASE}${url.startsWith('/') ? '' : '/'}${url}`
}

function normalizeGeneratedImage(image: GeneratedImage): GeneratedImage {
  return {
    ...image,
    url: toAbsoluteUrl(image.url),
  }
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, options)
  if (!response.ok) {
    const text = await response.text()
    throw new Error(text || `Request failed: ${response.status}`)
  }
  return (await response.json()) as T
}

export async function getModels(): Promise<ModelInfo[]> {
  const data = await request<{ models: ModelInfo[] }>('/models')
  return data.models
}

export async function getTemplates(): Promise<PromptTemplateMap> {
  const data = await request<{ templates: PromptTemplateMap }>('/prompt-templates')
  return data.templates
}

export async function saveTemplate(templateName: string, template: PromptSections): Promise<void> {
  await request('/prompt-templates', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ template_name: templateName, template }),
  })
}

export async function uploadSingle(file: File): Promise<{ path: string; url: string }> {
  const formData = new FormData()
  formData.append('file', file)
  const result = await request<{ path: string; url: string }>('/upload', {
    method: 'POST',
    body: formData,
  })
  return {
    ...result,
    url: toAbsoluteUrl(result.url),
  }
}

export async function uploadBatch(files: File[]): Promise<{ images: { path: string; url: string; name: string }[] }> {
  const formData = new FormData()
  files.forEach((file) => formData.append('files', file))
  const result = await request<{ images: { path: string; url: string; name: string }[] }>('/upload/batch', {
    method: 'POST',
    body: formData,
  })
  return {
    images: result.images.map((image) => ({
      ...image,
      url: toAbsoluteUrl(image.url),
    })),
  }
}

export async function generateSingle(payload: {
  model: string
  prompt_sections: PromptSections
  image_path: string
  image_count?: number
}): Promise<{ prompt: string; images: GeneratedImage[] }> {
  const result = await request<{ prompt: string; images: GeneratedImage[] }>('/generate', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
  return {
    ...result,
    images: result.images.map(normalizeGeneratedImage),
  }
}

export async function startGenerateSingle(payload: {
  model: string
  prompt_sections: PromptSections
  image_path: string
  image_count?: number
}): Promise<{ job_id: string; status: string }> {
  return request('/generate-async', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
}

export async function generateBatch(payload: {
  model: string
  prompt_sections: PromptSections
  images: string[]
  image_count?: number
}): Promise<{
  prompt: string
  count_products: number
  count_images: number
  results: { source_image: string; source_url: string; generated: GeneratedImage[] }[]
}> {
  const result = await request<{
    prompt: string
    count_products: number
    count_images: number
    results: { source_image: string; source_url: string; generated: GeneratedImage[] }[]
  }>('/generate-batch', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })

  return {
    ...result,
    results: result.results.map((item) => ({
      ...item,
      source_url: toAbsoluteUrl(item.source_url),
      generated: item.generated.map(normalizeGeneratedImage),
    })),
  }
}

export async function startGenerateBatch(payload: {
  model: string
  prompt_sections: PromptSections
  images: string[]
  image_count?: number
}): Promise<{ job_id: string; status: string }> {
  return request('/generate-batch-async', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
}

export async function getJob(jobId: string): Promise<{
  job_id: string
  job_type: 'single' | 'batch'
  status: 'queued' | 'running' | 'completed' | 'failed'
  progress?: { current?: number; total?: number; message?: string }
  result?: {
    prompt: string
    images?: GeneratedImage[]
    results?: { source_image: string; source_url: string; generated: GeneratedImage[] }[]
  }
  error?: string
}> {
  const job = await request<{
    job_id: string
    job_type: 'single' | 'batch'
    status: 'queued' | 'running' | 'completed' | 'failed'
    progress?: { current?: number; total?: number; message?: string }
    result?: {
      prompt: string
      images?: GeneratedImage[]
      results?: { source_image: string; source_url: string; generated: GeneratedImage[] }[]
    }
    error?: string
  }>(`/jobs/${jobId}`)

  if (job.result?.images) {
    job.result.images = job.result.images.map(normalizeGeneratedImage)
  }
  if (job.result?.results) {
    job.result.results = job.result.results.map((item) => ({
      ...item,
      source_url: toAbsoluteUrl(item.source_url),
      generated: item.generated.map(normalizeGeneratedImage),
    }))
  }

  return job
}
