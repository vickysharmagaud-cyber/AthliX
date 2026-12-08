import api from './api'

export const playerService = {
  getMe: () => api.get('/players/me').then((r) => r.data),
  updateMe: (payload) => api.put('/players/me', payload).then((r) => r.data),
  getDashboard: () => api.get('/players/me/dashboard').then((r) => r.data),
  getHistory: () => api.get('/players/me/history').then((r) => r.data),
  getPublicProfile: (playerId) => api.get(`/players/${playerId}`).then((r) => r.data),
}
