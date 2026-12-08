import api from './api'

export const analysisService = {
  start: (videoId) => api.post(`/analyses/${videoId}/start`).then((r) => r.data),
  getStatus: (analysisJobId) => api.get(`/analyses/${analysisJobId}/status`).then((r) => r.data),
  getReport: (analysisId) => api.get(`/analyses/${analysisId}/report`).then((r) => r.data),
  get: (analysisId) => api.get(`/analyses/${analysisId}`).then((r) => r.data),
}
