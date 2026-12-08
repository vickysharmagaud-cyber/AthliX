import api from './api'

export const drillService = {
  list: () => api.get('/drills').then((r) => r.data),
  recommended: () => api.get('/drills/recommended').then((r) => r.data),
  mine: () => api.get('/drills/me/all').then((r) => r.data),
  complete: (drillId, progress = 100) => api.post(`/drills/${drillId}/complete`, { progress }).then((r) => r.data),
}
