import type { GeneratedImage } from '../types'

type BatchResult = {
  source_image: string
  source_url: string
  generated: GeneratedImage[]
}

type BatchGalleryProps = {
  results: BatchResult[]
}

function BatchGallery({ results }: BatchGalleryProps) {
  return (
    <div className="panel">
      <h3 className="panel-title">Batch Results</h3>
      <p className="panel-subtitle">Each product includes the uploaded source and generated outputs.</p>
      <div className="space-y-5">
        {results.map((result, productIndex) => (
          <div key={result.source_image} className="rounded-2xl border border-slate-200 bg-slate-50 p-4">
            <p className="mb-2 text-sm font-semibold text-slate-800">Product {productIndex + 1}</p>
            <img src={result.source_url} alt="Source product" className="mb-3 h-44 w-full rounded-xl object-cover" />
            <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
              {result.generated.map((image, index) => (
                <div key={image.path} className="rounded-xl border border-slate-200 bg-white p-2">
                  <img src={image.url} alt={`Generated ${index + 1}`} className="h-36 w-full rounded-lg object-cover" />
                  <a
                    className="btn-primary mt-2 block w-full text-center"
                    href={image.url}
                    download={`product-${productIndex + 1}-${index + 1}.png`}
                  >
                    Download
                  </a>
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

export default BatchGallery
