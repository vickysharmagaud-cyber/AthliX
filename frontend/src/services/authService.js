import api from './api'

export const authService = {
  async register({ name, email, phone, password, role }) {
    const { data } = await api.post('/auth/register', { name, email: email || null, phone: phone || null, password, role })
    return data
  },
  async login({ identifier, password }) {
    const { data } = await api.post('/auth/login', { identifier, password })
    localStorage.setItem('athlix_access_token', data.access_token)
    localStorage.setItem('athlix_refresh_token', data.refresh_token)
    return data
  },
  async me() {
    const { data } = await api.get('/auth/me')
    return data
  },
  logout() {
    localStorage.removeItem('athlix_access_token')
    localStorage.removeItem('athlix_refresh_token')
  },
}
