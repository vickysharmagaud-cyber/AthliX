import api from './api'

export const scoutService = {
  playerPool: (params) => api.get('/scout/players', { params }).then((r) => r.data),
  playerDetails: (playerId) => api.get(`/scout/players/${playerId}`).then((r) => r.data),
  filters: () => api.get('/scout/filters').then((r) => r.data),
  getShortlist: () => api.get('/scout/shortlist').then((r) => r.data),
  addShortlist: (payload) => api.post('/scout/shortlist', payload).then((r) => r.data),
  updateShortlist: (id, payload) => api.put(`/scout/shortlist/${id}`, payload).then((r) => r.data),
  removeShortlist: (id) => api.delete(`/scout/shortlist/${id}`),
}
