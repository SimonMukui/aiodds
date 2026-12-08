import axios, { AxiosInstance, AxiosError, InternalAxiosRequestConfig } from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1'

class ApiClient {
  private client: AxiosInstance

  constructor() {
    this.client = axios.create({
      baseURL: API_BASE_URL,
      headers: {
        'Content-Type': 'application/json',
      },
      timeout: 30000,
    })

    // Request interceptor for auth
    this.client.interceptors.request.use(
      (config: InternalAxiosRequestConfig) => {
        const token = localStorage.getItem('access_token')
        if (token && config.headers) {
          config.headers.Authorization = `Bearer ${token}`
        }
        return config
      },
      (error) => Promise.reject(error)
    )

    // Response interceptor for error handling
    this.client.interceptors.response.use(
      (response) => response,
      async (error: AxiosError) => {
        if (error.response?.status === 401) {
          // Try to refresh token
          const refreshToken = localStorage.getItem('refresh_token')
          if (refreshToken) {
            try {
              const response = await axios.post(`${API_BASE_URL}/auth/refresh`, {
                refresh_token: refreshToken,
              })
              const { access_token, refresh_token: newRefreshToken } = response.data
              localStorage.setItem('access_token', access_token)
              localStorage.setItem('refresh_token', newRefreshToken)

              // Retry original request
              if (error.config) {
                error.config.headers.Authorization = `Bearer ${access_token}`
                return this.client.request(error.config)
              }
            } catch {
              // Refresh failed, logout
              localStorage.removeItem('access_token')
              localStorage.removeItem('refresh_token')
              window.location.href = '/login'
            }
          } else {
            window.location.href = '/login'
          }
        }
        return Promise.reject(error)
      }
    )
  }

  setAuthToken(token: string | null) {
    if (token) {
      this.client.defaults.headers.common['Authorization'] = `Bearer ${token}`
    } else {
      delete this.client.defaults.headers.common['Authorization']
    }
  }

  // Generic methods
  async get<T>(url: string, params?: any) {
    const response = await this.client.get<T>(url, { params })
    return response.data
  }

  async post<T>(url: string, data?: any) {
    const response = await this.client.post<T>(url, data)
    return response.data
  }

  async put<T>(url: string, data?: any) {
    const response = await this.client.put<T>(url, data)
    return response.data
  }

  async patch<T>(url: string, data?: any) {
    const response = await this.client.patch<T>(url, data)
    return response.data
  }

  async delete<T>(url: string) {
    const response = await this.client.delete<T>(url)
    return response.data
  }

  // Auth methods
  async login(email: string, password: string) {
    const response = await this.client.post('/auth/login', { email, password })
    const { access_token, refresh_token, user } = response.data
    localStorage.setItem('access_token', access_token)
    localStorage.setItem('refresh_token', refresh_token)
    this.setAuthToken(access_token)
    return { user, access_token, refresh_token }
  }

  async register(data: { email: string; password: string; name: string }) {
    const response = await this.client.post('/auth/register', data)
    return response.data
  }

  async logout() {
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    this.setAuthToken(null)
  }

  // Health
  async getHealth() {
    return this.get('/health')
  }

  async getFullHealth() {
    return this.get('/health/full')
  }

  // Matches
  async getMatches(params?: any) {
    return this.get('/matches', params)
  }

  async getMatch(id: string) {
    return this.get(`/matches/${id}`)
  }

  // Opportunities
  async getOpportunities(params?: any) {
    return this.get('/opportunities', params)
  }

  async getOpportunity(id: string) {
    return this.get(`/opportunities/${id}`)
  }

  // Alerts
  async getAlerts(params?: any) {
    return this.get('/alerts', params)
  }

  async acknowledgeAlert(id: string) {
    return this.post(`/alerts/${id}/acknowledge`)
  }

  // Odds
  async getOdds(params?: any) {
    return this.get('/odds', params)
  }

  // Backtesting
  async getBacktests(params?: any) {
    return this.get('/backtests', params)
  }

  async runBacktest(data: any) {
    return this.post('/backtests/run', data)
  }

  async getBacktest(id: string) {
    return this.get(`/backtests/${id}`)
  }

  // Settings
  async getSettings() {
    return this.get('/settings')
  }

  async updateSettings(data: any) {
    return this.put('/settings', data)
  }

  // Stats
  async getStatsOverview() {
    return this.get('/stats/overview')
  }

  // Models
  async getModels() {
    return this.get('/models')
  }

  async getModel(id: string) {
    return this.get(`/models/${id}`)
  }
}

export const api = new ApiClient()