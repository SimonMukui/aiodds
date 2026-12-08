import { create } from 'zustand'
import { persist } from 'zustand/middleware'

interface User {
  id: string
  email: string
  name: string
  role: string
  settings?: {
    theme: string
    notifications: {
      email: boolean
      push: boolean
      alerts: boolean
      opportunities: boolean
    }
    defaultSport: string
    autoRefresh: number
  }
}

interface AuthState {
  user: User | null
  accessToken: string | null
  refreshToken: string | null
  isAuthenticated: boolean
  isLoading: boolean
  initialize: () => Promise<void>
  login: (email: string, password: string) => Promise<void>
  register: (data: { email: string; password: string; name: string }) => Promise<void>
  logout: () => void
  updateUser: (user: Partial<User>) => void
  setTokens: (accessToken: string, refreshToken: string) => void
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set, get) => ({
      user: null,
      accessToken: null,
      refreshToken: null,
      isAuthenticated: false,
      isLoading: true,

      initialize: async () => {
        const accessToken = localStorage.getItem('access_token')
        const refreshToken = localStorage.getItem('refresh_token')

        if (accessToken && refreshToken) {
          set({ accessToken, refreshToken, isAuthenticated: true })
          try {
            const { api } = await import('../services/api')
            api.setAuthToken(accessToken)
            const response = await api.get('/auth/me')
            set({ user: response.data, isLoading: false })
          } catch {
            // Token invalid, clear storage
            localStorage.removeItem('access_token')
            localStorage.removeItem('refresh_token')
            set({ user: null, accessToken: null, refreshToken: null, isAuthenticated: false, isLoading: false })
          }
        } else {
          set({ isLoading: false })
        }
      },

      login: async (email: string, password: string) => {
        const { api } = await import('../services/api')
        const { user, access_token, refresh_token } = await api.login(email, password)
        set({ user, accessToken: access_token, refreshToken: refresh_token, isAuthenticated: true })
      },

      register: async (data: { email: string; password: string; name: string }) => {
        const { api } = await import('../services/api')
        await api.register(data)
        // Auto-login after registration
        await get().login(data.email, data.password)
      },

      logout: () => {
        const { api } = require('../services/api')
        api.logout()
        localStorage.removeItem('access_token')
        localStorage.removeItem('refresh_token')
        set({ user: null, accessToken: null, refreshToken: null, isAuthenticated: false })
      },

      updateUser: (userData: Partial<User>) => {
        set((state) => ({
          user: state.user ? { ...state.user, ...userData } : null,
        }))
      },

      setTokens: (accessToken: string, refreshToken: string) => {
        localStorage.setItem('access_token', accessToken)
        localStorage.setItem('refresh_token', refreshToken)
        set({ accessToken, refreshToken, isAuthenticated: true })
        const { api } = require('../services/api')
        api.setAuthToken(accessToken)
      },
    }),
    {
      name: 'auth-storage',
      partialize: (state) => ({
        user: state.user,
        accessToken: state.accessToken,
        refreshToken: state.refreshToken,
        isAuthenticated: state.isAuthenticated,
      }),
    }
  )
)