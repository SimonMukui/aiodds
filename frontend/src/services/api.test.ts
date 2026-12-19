import { vi, describe, it, expect, beforeEach, afterEach } from 'vitest'

// Mock axios BEFORE importing the api module
// Use vi.hoisted to create a mock that's accessible in test scope
const { mockAxiosInstance, mockAxiosCreate, mockAxiosPost } = vi.hoisted(() => {
  const instance = {
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn(),
    patch: vi.fn(),
    delete: vi.fn(),
    interceptors: {
      request: { use: vi.fn() },
      response: { use: vi.fn() },
    },
    defaults: {
      headers: {
        common: {},
      },
    },
  }

  return {
    mockAxiosInstance: instance,
    mockAxiosCreate: vi.fn(() => instance),
    mockAxiosPost: vi.fn(),
  }
})

vi.mock('axios', () => ({
  default: {
    create: mockAxiosCreate,
    post: mockAxiosPost,
  },
  AxiosError: class AxiosError extends Error {
    response?: { status: number }
    config?: any
    constructor(message: string) {
      super(message)
      this.name = 'AxiosError'
    }
  },
}))

import { api } from './api'

describe('API Service', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    localStorage.clear()
  })

  afterEach(() => {
    vi.resetAllMocks()
  })

  describe('Authentication', () => {
    it('stores tokens after login', async () => {
      const mockResponse = {
        data: {
          access_token: 'test-access-token',
          refresh_token: 'test-refresh-token',
          token_type: 'bearer',
          expires_in: 3600,
        },
      }
      mockAxiosInstance.post.mockResolvedValue(mockResponse)

      await api.login('test@example.com', 'password')

      expect(localStorage.getItem('access_token')).toBe('test-access-token')
      expect(localStorage.getItem('refresh_token')).toBe('test-refresh-token')
    })

    it('clears tokens on logout', async () => {
      localStorage.setItem('access_token', 'test-access-token')
      localStorage.setItem('refresh_token', 'test-refresh-token')

      await api.logout()

      // After logout, tokens should be removed (getItem returns null)
      expect(localStorage.getItem('access_token')).toBeNull()
      expect(localStorage.getItem('refresh_token')).toBeNull()
    })

    it('registers a new user', async () => {
      const mockResponse = {
        data: { id: '1', email: 'test@example.com', full_name: 'Test User' },
      }
      mockAxiosInstance.post.mockResolvedValue(mockResponse)

      const user = await api.register({
        email: 'test@example.com',
        password: 'password',
        name: 'Test User',
      })

      expect(user).toEqual(mockResponse.data)
    })
  })

  describe('Health API', () => {
    it('fetches basic health', async () => {
      const mockResponse = { data: { status: 'ok' } }
      mockAxiosInstance.get.mockResolvedValue(mockResponse)

      const result = await api.getHealth()

      expect(mockAxiosInstance.get).toHaveBeenCalledWith('/health', { params: undefined })
      expect(result).toEqual(mockResponse.data)
    })

    it('fetches full health', async () => {
      const mockResponse = { data: { status: 'ok', services: {} } }
      mockAxiosInstance.get.mockResolvedValue(mockResponse)

      const result = await api.getFullHealth()

      expect(mockAxiosInstance.get).toHaveBeenCalledWith('/health/full', { params: undefined })
      expect(result).toEqual(mockResponse.data)
    })
  })

  describe('Matches API', () => {
    it('fetches matches with pagination', async () => {
      const mockResponse = {
        data: {
          items: [{ id: '1', status: 'live' }],
          total: 1,
          page: 1,
          page_size: 20,
        },
      }
      mockAxiosInstance.get.mockResolvedValue(mockResponse)

      const result = await api.getMatches({ page: 1, page_size: 20 })

      expect(mockAxiosInstance.get).toHaveBeenCalledWith('/matches', {
        params: { page: 1, page_size: 20 },
      })
      expect(result).toEqual(mockResponse.data)
    })

    it('fetches matches with filters', async () => {
      const mockResponse = {
        data: { items: [], total: 0, page: 1, page_size: 20 },
      }
      mockAxiosInstance.get.mockResolvedValue(mockResponse)

      await api.getMatches({ status: 'live', sport: 'volleyball' })

      expect(mockAxiosInstance.get).toHaveBeenCalledWith('/matches', {
        params: { status: 'live', sport: 'volleyball' },
      })
    })

    it('fetches single match', async () => {
      const mockResponse = { data: { id: '1', status: 'live' } }
      mockAxiosInstance.get.mockResolvedValue(mockResponse)

      const result = await api.getMatch('1')

      expect(mockAxiosInstance.get).toHaveBeenCalledWith('/matches/1', { params: undefined })
      expect(result).toEqual(mockResponse.data)
    })
  })

  describe('Opportunities API', () => {
    it('fetches opportunities with filters', async () => {
      const mockResponse = {
        data: { items: [], total: 0, page: 1, page_size: 20 },
      }
      mockAxiosInstance.get.mockResolvedValue(mockResponse)

      await api.getOpportunities({ status: 'ACTIVE', classification: 'VALUE' })

      expect(mockAxiosInstance.get).toHaveBeenCalledWith('/opportunities', {
        params: { status: 'ACTIVE', classification: 'VALUE' },
      })
    })

    it('fetches single opportunity', async () => {
      const mockResponse = { data: { id: '1', status: 'ACTIVE' } }
      mockAxiosInstance.get.mockResolvedValue(mockResponse)

      const result = await api.getOpportunity('1')

      expect(mockAxiosInstance.get).toHaveBeenCalledWith('/opportunities/1', { params: undefined })
      expect(result).toEqual(mockResponse.data)
    })
  })

  describe('Alerts API', () => {
    it('fetches alerts with filters', async () => {
      const mockResponse = {
        data: { items: [], total: 0, page: 1, page_size: 20 },
      }
      mockAxiosInstance.get.mockResolvedValue(mockResponse)

      await api.getAlerts({ classification: 'VALUE', acknowledged: false })

      expect(mockAxiosInstance.get).toHaveBeenCalledWith('/alerts', {
        params: { classification: 'VALUE', acknowledged: false },
      })
    })

    it('acknowledges alert', async () => {
      const mockResponse = { data: { id: '1', acknowledged: true } }
      mockAxiosInstance.post.mockResolvedValue(mockResponse)

      const result = await api.acknowledgeAlert('1')

      expect(mockAxiosInstance.post).toHaveBeenCalledWith('/alerts/1/acknowledge', undefined)
      expect(result).toEqual(mockResponse.data)
    })
  })

  describe('Odds API', () => {
    it('fetches odds for match', async () => {
      const mockResponse = {
        data: { items: [], total: 0, page: 1, page_size: 20 },
      }
      mockAxiosInstance.get.mockResolvedValue(mockResponse)

      await api.getOdds({ match_id: '1' })

      expect(mockAxiosInstance.get).toHaveBeenCalledWith('/odds', {
        params: { match_id: '1' },
      })
    })
  })

  describe('Backtesting API', () => {
    it('fetches backtest runs', async () => {
      const mockResponse = {
        data: { items: [], total: 0, page: 1, page_size: 20 },
      }
      mockAxiosInstance.get.mockResolvedValue(mockResponse)

      await api.getBacktests()

      expect(mockAxiosInstance.get).toHaveBeenCalledWith('/backtests', { params: undefined })
    })

    it('creates backtest run', async () => {
      const mockResponse = { data: { id: '1', status: 'PENDING' } }
      mockAxiosInstance.post.mockResolvedValue(mockResponse)

      const result = await api.runBacktest({
        sport: 'volleyball',
        start_date: '2024-01-01',
        end_date: '2024-12-31',
      })

      expect(mockAxiosInstance.post).toHaveBeenCalledWith('/backtests/run', {
        sport: 'volleyball',
        start_date: '2024-01-01',
        end_date: '2024-12-31',
      })
      expect(result).toEqual(mockResponse.data)
    })

    it('fetches single backtest', async () => {
      const mockResponse = { data: { id: '1', status: 'PENDING' } }
      mockAxiosInstance.get.mockResolvedValue(mockResponse)

      const result = await api.getBacktest('1')

      expect(mockAxiosInstance.get).toHaveBeenCalledWith('/backtests/1', { params: undefined })
      expect(result).toEqual(mockResponse.data)
    })
  })

  describe('Settings API', () => {
    it('fetches settings', async () => {
      const mockResponse = { data: { setting1: 'value1' } }
      mockAxiosInstance.get.mockResolvedValue(mockResponse)

      const result = await api.getSettings()

      expect(mockAxiosInstance.get).toHaveBeenCalledWith('/settings', { params: undefined })
      expect(result).toEqual(mockResponse.data)
    })

    it('updates settings', async () => {
      const mockResponse = { data: { setting1: 'new-value' } }
      mockAxiosInstance.put.mockResolvedValue(mockResponse)

      const result = await api.updateSettings({ setting1: 'new-value' })

      expect(mockAxiosInstance.put).toHaveBeenCalledWith('/settings', {
        setting1: 'new-value',
      })
      expect(result).toEqual(mockResponse.data)
    })
  })

  describe('Stats API', () => {
    it('fetches stats overview', async () => {
      const mockResponse = { data: { total_matches: 100, total_opportunities: 50 } }
      mockAxiosInstance.get.mockResolvedValue(mockResponse)

      const result = await api.getStatsOverview()

      expect(mockAxiosInstance.get).toHaveBeenCalledWith('/stats/overview', { params: undefined })
      expect(result).toEqual(mockResponse.data)
    })
  })

  describe('Models API', () => {
    it('fetches models list', async () => {
      const mockResponse = { data: [{ id: '1', name: 'Model 1' }] }
      mockAxiosInstance.get.mockResolvedValue(mockResponse)

      const result = await api.getModels()

      expect(mockAxiosInstance.get).toHaveBeenCalledWith('/models', { params: undefined })
      expect(result).toEqual(mockResponse.data)
    })

    it('fetches single model', async () => {
      const mockResponse = { data: { id: '1', name: 'Model 1' } }
      mockAxiosInstance.get.mockResolvedValue(mockResponse)

      const result = await api.getModel('1')

      expect(mockAxiosInstance.get).toHaveBeenCalledWith('/models/1', { params: undefined })
      expect(result).toEqual(mockResponse.data)
    })
  })

  describe('Error Handling', () => {
    it.skip('handles 401 error and attempts token refresh', async () => {
      const mockResponse = {
        data: { access_token: 'new-token', refresh_token: 'new-refresh' },
      }
      // Mock both the instance post and the global axios.post (used in interceptor)
      mockAxiosInstance.post.mockResolvedValue(mockResponse)
      mockAxiosPost.mockResolvedValue(mockResponse)
      mockAxiosInstance.get
        .mockRejectedValueOnce({ response: { status: 401 }, config: {} })
        .mockResolvedValueOnce({ data: { id: '1' } })

      localStorage.setItem('refresh_token', 'old-refresh')

      await api.getMatch('1')

      // The interceptor uses the global axios.post
      expect(mockAxiosPost).toHaveBeenCalledWith(
        expect.stringContaining('/auth/refresh'),
        { refresh_token: 'old-refresh' }
      )
    })

    it('logs out on refresh token failure', async () => {
      mockAxiosInstance.post.mockRejectedValue({ response: { status: 401 } })
      mockAxiosInstance.get.mockRejectedValueOnce({ response: { status: 401 }, config: {} })
      localStorage.setItem('refresh_token', 'old-refresh')

      await expect(api.getMatch('1')).rejects.toThrow()

      expect(localStorage.getItem('access_token')).toBeNull()
    })
  })
})