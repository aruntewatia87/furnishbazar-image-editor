import type { ModelInfo } from '../types'

type ModelSelectorProps = {
  models: ModelInfo[]
  selectedModel: string
  onChange: (modelName: string) => void
}

function ModelSelector({ models, selectedModel, onChange }: ModelSelectorProps) {
  return (
    <div className="panel">
      <h3 className="panel-title">Select Model</h3>
      <p className="panel-subtitle">Choose the active AI model for image generation.</p>
      <select
        value={selectedModel}
        onChange={(event) => onChange(event.target.value)}
        className="field"
      >
        <option value="">Select model</option>
        {models.map((model) => (
          <option key={model.name} value={model.name}>
            {model.name} ({model.provider})
          </option>
        ))}
      </select>
    </div>
  )
}

export default ModelSelector
