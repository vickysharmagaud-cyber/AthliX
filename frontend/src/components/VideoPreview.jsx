export default function VideoPreview({ src }) {
  if (!src) return null
  return <video controls className="w-full rounded-2xl bg-black" src={src}>Your browser does not support video playback.</video>
}
