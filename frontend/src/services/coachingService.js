import api from './api'

/** AI coaching feedback (Grok runs on the backend only; the browser never sees an API key). */
export const coachingService = {
  // Read-only: returns the saved/in-progress state, never triggers the LLM.
  get: (analysisId) => api.get(`/analyses/${analysisId}/coaching`).then((r) => r.data),
  // Idempotent: generates once per analysis, later calls return the saved feedback.
  generate: (analysisId) => api.post(`/analyses/${analysisId}/coaching`).then((r) => r.data),
}
