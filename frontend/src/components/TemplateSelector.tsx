import { useState } from 'react'
import type { PromptSections, PromptTemplateMap } from '../types'

type TemplateSelectorProps = {
  templates: PromptTemplateMap
  selectedTemplate: string
  onSelectTemplate: (templateName: string) => void
  onSaveTemplate: (templateName: string) => void
}

function TemplateSelector({
  templates,
  selectedTemplate,
  onSelectTemplate,
  onSaveTemplate,
}: TemplateSelectorProps) {
  const [customName, setCustomName] = useState('')

  return (
    <div className="panel">
      <h3 className="panel-title">Prompt Template Manager</h3>
      <p className="panel-subtitle">Pick a base template, customize it, and save your own variants.</p>
      <select
        value={selectedTemplate}
        onChange={(event) => onSelectTemplate(event.target.value)}
        className="field mb-3"
      >
        <option value="">Select template</option>
        {Object.keys(templates).map((name) => (
          <option key={name} value={name}>
            {name}
          </option>
        ))}
      </select>

      <div className="flex gap-2">
        <input
          value={customName}
          onChange={(event) => setCustomName(event.target.value)}
          placeholder="custom_template_name"
          className="field flex-1"
        />
        <button
          onClick={() => customName.trim() && onSaveTemplate(customName.trim())}
          className="btn-primary"
        >
          Save Custom Template
        </button>
      </div>
    </div>
  )
}

export default TemplateSelector
