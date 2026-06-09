import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Add error handling interceptor
api.interceptors.response.use(
  response => response,
  error => {
    if (error.response?.status === 404) {
      throw new Error('GitHub user not found. Please check the username.')
    }
    if (error.response?.status === 400) {
      throw new Error(error.response.data?.detail || 'Invalid request')
    }
    if (error.response?.status === 500) {
      throw new Error('Server error. Please try again later.')
    }
    throw error
  }
)

export const apiService = {
  // Analysis endpoints
  analyzeProfile: async (username) => {
    const response = await api.post('/analyze', { username })
    return response.data
  },

  analyzeProfileExtended: async (username) => {
    const response = await api.post('/analyze/extended', { username })
    return response.data
  },

  // Recommendations
  getRecommendations: async (username) => {
    const response = await api.get(`/recommendations/${username}`)
    return response.data
  },

  // Feature importance
  getFeatureImportance: async () => {
    const response = await api.get('/feature-importance')
    return response.data
  },

  // Model training
  trainModel: async () => {
    const response = await api.post('/train')
    return response.data
  },

  // Health check
  healthCheck: async () => {
    const response = await api.get('/health')
    return response.data
  },
}

export default apiService
