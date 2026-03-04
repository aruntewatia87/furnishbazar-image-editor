import type { GeneratedImage } from '../types'

type GalleryProps = {
  images: GeneratedImage[]
  title?: string
}

function Gallery({ images, title = 'Generated Images' }: GalleryProps) {
  const download = async (url: string, name: string) => {
    const response = await fetch(url)
    const blob = await response.blob()
    const objectUrl = URL.createObjectURL(blob)
    const anchor = document.createElement('a')
    anchor.href = objectUrl
    anchor.download = name
    anchor.click()
    URL.revokeObjectURL(objectUrl)
  }

  return (
    <div className="panel">
      <h3 className="panel-title">{title}</h3>
      <p className="panel-subtitle">Review and download generated outputs.</p>
      <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
        {images.map((image, index) => (
          <div key={image.path} className="rounded-2xl border border-slate-200 bg-slate-50 p-3">
            <img src={image.url} alt={`Generated ${index + 1}`} className="h-48 w-full rounded-xl object-cover" />
            <p className="mt-2 text-xs font-medium text-slate-500">Image {index + 1}</p>
            <button
              onClick={() => download(image.url, `generated-${index + 1}.png`)}
              className="btn-primary mt-2 w-full"
            >
              Download Image
            </button>
          </div>
        ))}
      </div>
    </div>
  )
}

export default Gallery
