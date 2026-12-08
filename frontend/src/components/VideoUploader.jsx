import { useRef, useState } from 'react'
import { UploadCloud } from 'lucide-react'
import { validateVideoFile } from '../utils/validators'
import { videoService } from '../services/videoService'
import ErrorMessage from './ErrorMessage'
import Button from './Button'

export default function VideoUploader({ onUploaded }) {
  const inputRef = useRef(null)
  const [file, setFile] = useState(null)
  const [progress, setProgress] = useState(0)
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState(null)

  const handleFile = (f) => {
    const err = validateVideoFile(f)
    if (err) { setError(err); setFile(null); return }
    setError(null); setFile(f)
  }
  const handleUpload = async () => {
    if (!file) return
    setUploading(true); setError(null)
    try { onUploaded?.(await videoService.upload(file, setProgress)) }
    catch (e) { setError(e?.response?.data?.error?.message || 'Upload failed. Please try a different video.') }
    finally { setUploading(false) }
  }

  return (
    <div className="rounded-2xl border-2 border-dashed border-brand-300 bg-white p-10 shadow-[0_12px_35px_rgba(249,115,22,0.07)] text-center">
      <input ref={inputRef} type="file" accept="video/mp4,video/quicktime,video/webm" className="hidden" onChange={(e) => handleFile(e.target.files[0])} />
      <div className="mx-auto mb-3 flex h-14 w-14 items-center justify-center rounded-2xl bg-brand-50"><UploadCloud className="text-brand-500" size={28} /></div>
      <p className="mb-1 font-semibold text-slate-900">Upload your batting video</p>
      <p className="mb-5 text-xs text-slate-500">MP4 / MOV / WebM • up to 30 seconds • full body visible • good lighting</p>
      {file && <div className="mb-4 text-sm text-slate-600">{file.name} ({(file.size / (1024 * 1024)).toFixed(1)} MB)</div>}
      <ErrorMessage message={error} />
      <div className="mt-3 flex justify-center gap-3">
        <Button variant="secondary" onClick={() => inputRef.current.click()}>Choose Video</Button>
        <Button onClick={handleUpload} disabled={!file || uploading}>{uploading ? `Uploading… ${progress}%` : 'Upload & Analyze'}</Button>
      </div>
    </div>
  )
}
