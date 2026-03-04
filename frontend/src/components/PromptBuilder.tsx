import type { PromptSections } from '../types'

type PromptBuilderProps = {
  sections: PromptSections
  onChange: (sections: PromptSections) => void
}

function PromptBuilder({ sections, onChange }: PromptBuilderProps) {
  const updateField = (key: keyof PromptSections, value: string | string[]) => {
    onChange({ ...sections, [key]: value })
  }

  const updateListFromInput = (key: 'positive_prompts' | 'negative_prompts', value: string) => {
    const items = value
      .split('\n')
      .map((line) => line.trim())
      .filter(Boolean)
    updateField(key, items)
  }

  return (
    <div className="panel">
      <h3 className="panel-title">Prompt Builder</h3>
      <p className="panel-subtitle">Edit each prompt section used by the backend structured prompt engine.</p>
      <div className="grid gap-4">
        <div>
          <h4 className="mb-1 text-sm font-semibold tracking-wide text-slate-800">ROLE</h4>
          <p className="mb-2 text-xs text-slate-600">Define the AI role and overall behavior for generation.</p>
          <textarea
            value={sections.role}
            onChange={(event) => updateField('role', event.target.value)}
            placeholder="ROLE"
            rows={4}
            className="field min-h-[108px] resize-y"
          />
        </div>

        <div>
          <h4 className="mb-1 text-sm font-semibold tracking-wide text-slate-800">PRODUCT LOCK</h4>
          <p className="mb-2 text-xs text-slate-600">Specify what product attributes must remain unchanged.</p>
          <textarea
            value={sections.product_lock}
            onChange={(event) => updateField('product_lock', event.target.value)}
            placeholder="PRODUCT LOCK"
            rows={4}
            className="field min-h-[108px] resize-y"
          />
        </div>

        <div>
          <h4 className="mb-1 text-sm font-semibold tracking-wide text-slate-800">IMAGE REQUIREMENTS</h4>
          <p className="mb-2 text-xs text-slate-600">Describe camera, lighting, quality, scene, and composition requirements.</p>
          <textarea
            value={sections.image_requirements}
            onChange={(event) => updateField('image_requirements', event.target.value)}
            placeholder="IMAGE REQUIREMENTS"
            rows={4}
            className="field min-h-[108px] resize-y"
          />
        </div>

        <div>
          <h4 className="mb-1 text-sm font-semibold tracking-wide text-slate-800">POSITIVE PROMPTS</h4>
          <p className="mb-2 text-xs text-slate-600">Add desired qualities and style keywords (one per line).</p>
          <textarea
            value={sections.positive_prompts.join('\n')}
            onChange={(event) => updateListFromInput('positive_prompts', event.target.value)}
            placeholder="POSITIVE PROMPTS (one per line)"
            rows={4}
            className="field min-h-[108px] resize-y"
          />
        </div>

        <div>
          <h4 className="mb-1 text-sm font-semibold tracking-wide text-slate-800">NEGATIVE PROMPTS</h4>
          <p className="mb-2 text-xs text-slate-600">Add things to avoid in outputs (one per line).</p>
          <textarea
            value={sections.negative_prompts.join('\n')}
            onChange={(event) => updateListFromInput('negative_prompts', event.target.value)}
            placeholder="NEGATIVE PROMPTS (one per line)"
            rows={4}
            className="field min-h-[108px] resize-y"
          />
        </div>

        <div>
          <h4 className="mb-1 text-sm font-semibold tracking-wide text-slate-800">OUTPUT FORMAT</h4>
          <p className="mb-2 text-xs text-slate-600">Define image count, shot list, framing, and aspect ratio instructions.</p>
          <textarea
            value={sections.output_format}
            onChange={(event) => updateField('output_format', event.target.value)}
            placeholder="OUTPUT FORMAT"
            rows={4}
            className="field min-h-[108px] resize-y"
          />
        </div>
      </div>
    </div>
  )
}

export default PromptBuilder
