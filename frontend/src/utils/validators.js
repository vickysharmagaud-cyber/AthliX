export function isValidEmail(email) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)
}

export function isStrongEnoughPassword(pw) {
  return typeof pw === 'string' && pw.length >= 8
}

const ALLOWED_VIDEO_TYPES = ['video/mp4', 'video/quicktime', 'video/webm']
const MAX_SIZE_MB = 100

export function validateVideoFile(file) {
  if (!file) return 'Please choose a video file.'
  if (!ALLOWED_VIDEO_TYPES.includes(file.type)) return 'Only MP4, MOV, or WebM videos are supported.'
  if (file.size > MAX_SIZE_MB * 1024 * 1024) return `File exceeds the ${MAX_SIZE_MB}MB limit.`
  return null
}
