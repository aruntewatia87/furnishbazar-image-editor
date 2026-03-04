type BatchUploaderProps = {
  onSelect: (files: File[]) => void
  selectedFiles: File[]
}

function BatchUploader({ onSelect, selectedFiles }: BatchUploaderProps) {
  return (
    <div className="panel">
      <h3 className="panel-title">Batch Upload Mode</h3>
      <p className="panel-subtitle">Upload multiple products and generate a full catalog set in one run.</p>
      <input
        type="file"
        accept="image/*"
        multiple
        onChange={(event) => onSelect(Array.from(event.target.files ?? []))}
        className="field"
      />
      <p className="mt-3 text-sm text-slate-700">Selected files: <span className="font-semibold">{selectedFiles.length}</span></p>
      <ul className="mt-2 max-h-32 space-y-1 overflow-auto rounded-xl border border-slate-200 bg-slate-50 p-2 text-xs text-slate-600">
        {selectedFiles.map((file) => (
          <li key={file.name} className="truncate">{file.name}</li>
        ))}
      </ul>
    </div>
  )
}

export default BatchUploader
