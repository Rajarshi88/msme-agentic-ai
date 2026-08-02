import axios from 'axios'

const BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

const api = axios.create({ baseURL: BASE_URL })

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

export async function login(email, password) {
  const params = new URLSearchParams()
  params.append('username', email)
  params.append('password', password)
  const res = await api.post('/auth/login', params, {
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
  })
  return res.data
}

export const getProducts = () => api.get('/inventory/products').then((r) => r.data)
export const getAlerts = () => api.get('/inventory/alerts').then((r) => r.data)
export const acknowledgeAlert = (id) => api.post(`/inventory/alerts/${id}/acknowledge`)
export const getForecasts = (productId) => api.get(`/inventory/forecasts/${productId}`).then((r) => r.data)
export const runForecast = () => api.post('/inventory/run-forecast').then((r) => r.data)

export const getReengagementEvents = () => api.get('/reengagement/events').then((r) => r.data)
export const previewCustomers = (productId) => api.get(`/reengagement/customers/${productId}`).then((r) => r.data)
export const triggerReengagement = (productId) => api.post(`/reengagement/trigger/${productId}`).then((r) => r.data)

export default api
