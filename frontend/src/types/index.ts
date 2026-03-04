export type PromptSections = {
  role: string
  product_lock: string
  image_requirements: string
  positive_prompts: string[]
  negative_prompts: string[]
  output_format: string
}

export type ModelInfo = {
  name: string
  provider: string
  api_type: string
}

export type GeneratedImage = {
  path: string
  url: string
}

export type PromptTemplateMap = Record<string, PromptSections>
