type ImageUploaderProps = {
  onSelect: (file: File | null) => void
  previewUrl?: string
}

function ImageUploader({ onSelect, previewUrl }: ImageUploaderProps) {
  return (
    <div className="panel">
      <h3 className="panel-title">Upload Image</h3>
      <p className="panel-subtitle">Select a single furniture product image as the reference.</p>
      <input
        type="file"
        accept="image/*"
        onChange={(event) => onSelect(event.target.files?.[0] ?? null)}
        className="field"
      />
      {previewUrl && (
        <div className="mt-4 rounded-xl border border-slate-200 p-2">
          <img src={previewUrl} alt="Uploaded product" className="h-56 w-full rounded-lg object-cover" />
        </div>
      )}
    </div>
  )
}

export default ImageUploader
