import axios from 'axios'
import Cookies from 'js-cookie'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

const api = axios.create({
  baseURL: `${API_URL}/api/v1`,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Add token to requests
api.interceptors.request.use((config) => {
  const token = Cookies.get('access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Handle 401 errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      Cookies.remove('access_token')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export default api

// Auth API
export const authAPI = {
  register: async (data: {
    name: string
    email: string
    password: string
    city: string
    otp: string
  }) => {
    const response = await api.post('/auth/register', data)
    return response.data
  },
  login: async (data: { email: string; password: string; otp: string }) => {
    const response = await api.post('/auth/login', data)
    return response.data
  },
}

// Matches API
export const matchesAPI = {
  create: async (data: {
    city: string
    location: { lat: number; lng: number }
    date_time: string
    required_players: number
    venue_id?: number
  }) => {
    const response = await api.post('/matches', data)
    return response.data
  },
  list: async (city?: string) => {
    const params = city ? { city } : {}
    const response = await api.get('/matches', { params })
    return response.data
  },
  get: async (id: number) => {
    const response = await api.get(`/matches/${id}`)
    return response.data
  },
  join: async (id: number) => {
    const response = await api.post(`/matches/${id}/join`)
    return response.data
  },
  complete: async (id: number) => {
    const response = await api.post(`/matches/${id}/complete`)
    return response.data
  },
}

// Ratings API
export const ratingsAPI = {
  create: async (data: {
    match_id: number
    to_user_id: number
    stars: number
  }) => {
    const response = await api.post('/ratings', data)
    return response.data
  },
  getUserRatings: async (userId: number) => {
    const response = await api.get(`/ratings/users/${userId}`)
    return response.data
  },
}

// Venues API
export const venuesAPI = {
  create: async (data: {
    name: string
    city: string
    location: { lat: number; lng: number }
  }) => {
    const response = await api.post('/venues', data)
    return response.data
  },
  get: async (id: number) => {
    const response = await api.get(`/venues/${id}`)
    return response.data
  },
  getStats: async (id: number) => {
    const response = await api.get(`/venues/${id}/stats`)
    return response.data
  },
}

// Users API
export const usersAPI = {
  getMe: async () => {
    const response = await api.get('/users/me')
    return response.data
  },
  get: async (id: number) => {
    const response = await api.get(`/users/${id}`)
    return response.data
  },
}

