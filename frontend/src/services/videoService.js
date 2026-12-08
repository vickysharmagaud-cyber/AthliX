import api from './api'

export const videoService = {
  upload: (file, onProgress) => {
    const form = new FormData()
    form.append('file', file)
    return api
      .post('/videos/upload', form, {
        headers: { 'Content-Type': 'multipart/form-data' },
        onUploadProgress: (evt) => onProgress?.(Math.round((evt.loaded * 100) / evt.total)),
      })
      .then((r) => r.data)
  },
  list: () => api.get('/videos').then((r) => r.data),
  get: (id) => api.get(`/videos/${id}`).then((r) => r.data),
  remove: (id) => api.delete(`/videos/${id}`),
}
