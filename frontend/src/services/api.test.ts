import { vi, describe, it, expect, beforeEach, afterEach } from 'vitest'
import { api, apiClient } from './api'
import axios from 'axios'

// Mock axios
vi.mock('axios')
const mockedAxios = vi.mocked(axios)

describe('API Service', () => {
  const mockAxiosInstance = {
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn(),
    patch: vi.fn(),
    delete: vi.fn(),
    interceptors: {
      request: { use: vi.fn() },
      response: { use: vi.fn() },
    },
  }

  beforeEach(() => {
    mockedAxios.create.mockReturnValue(mockAxiosInstance as any)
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

      await api.auth.login('test@example.com', 'password')

      expect(localStorage.getItem('access_token')).toBe('test-access-token')
      expect(localStorage.getItem('refresh_token')).toBe('test-refresh-token')
    })

    it('clears tokens on logout', async () => {
      localStorage.setItem('access_token', 'test-access-token')
      localStorage.setItem('refresh_token', 'test-refresh-token')

      await api.auth.logout()

      expect(localStorage.getItem('access_token')).toBeNull()
      expect(localStorage.getItem('refresh_token')).toBeNull()
    })

    it('refreshes access token', async () => {
      localStorage.setItem('refresh_token', 'test-refresh-token')
      const mockResponse = {
        data: {
          access_token: 'new-access-token',
          refresh_token: 'new-refresh-token',
          token_type: 'bearer',
          expires_in: 3600,
        },
      }
      mockAxiosInstance.post.mockResolvedValue(mockResponse)

      await api.auth.refreshToken()

      expect(mockAxiosInstance.post).toHaveBeenCalledWith('/auth/refresh', {
        refresh_token: 'test-refresh-token',
      })
      expect(localStorage.getItem('access_token')).toBe('new-access-token')
    })

    it('gets current user', async () => {
      const mockResponse = {
        data: { id: '1', email: 'test@example.com', full_name: 'Test User' },
      }
      mockAxiosInstance.get.mockResolvedValue(mockResponse)

      const user = await api.auth.getCurrentUser()

      expect(user).toEqual(mockResponse.data)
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

      const result = await api.matches.list({ page: 1, page_size: 20 })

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

      await api.matches.list({ status: 'live', sport: 'volleyball' })

      expect(mockAxiosInstance.get).toHaveBeenCalledWith('/matches', {
        params: { status: 'live', sport: 'volleyball' },
      })
    })

    it('fetches single match', async () => {
      const mockResponse = { data: { id: '1', status: 'live' } }
      mockAxiosInstance.get.mockResolvedValue(mockResponse)

      const result = await api.matches.get('1')

      expect(mockAxiosInstance.get).toHaveBeenCalledWith('/matches/1')
      expect(result).toEqual(mockResponse.data)
    })

    it('fetches live matches', async () => {
      const mockResponse = { data: [{ id: '1', status: 'live' }] }
      mockAxiosInstance.get.mockResolvedValue(mockResponse)

      const result = await api.matches.getLive()

      expect(mockAxiosInstance.get).toHaveBeenCalledWith('/matches/live')
      expect(result).toEqual(mockResponse.data)
    })
  })

  describe('Opportunities API', () => {
    it('fetches opportunities with filters', async () => {
      const mockResponse = {
        data: { items: [], total: 0, page: 1, page_size: 20 },
      }
      mockAxiosInstance.get.mockResolvedValue(mockResponse)

      await api.opportunities.list({ status: 'ACTIVE', classification: 'VALUE' })

      expect(mockAxiosInstance.get).toHaveBeenCalledWith('/opportunities', {
        params: { status: 'ACTIVE', classification: 'VALUE' },
      })
    })

    it('fetches active opportunities', async () => {
      const mockResponse = { data: [{ id: '1', status: 'ACTIVE' }] }
      mockAxiosInstance.get.mockResolvedValue(mockResponse)

      const result = await api.opportunities.getActive()

      expect(mockAxiosInstance.get).toHaveBeenCalledWith('/opportunities/active')
      expect(result).toEqual(mockResponse.data)
    })
  })

  describe('Alerts API', () => {
    it('fetches alerts with filters', async () => {
      const mockResponse = {
        data: { items: [], total: 0, page: 1, page_size: 20 },
      }
      mockAxiosInstance.get.mockResolvedValue(mockResponse)

      await api.alerts.list({ classification: 'VALUE', acknowledged: false })

      expect(mockAxiosInstance.get).toHaveBeenCalledWith('/alerts', {
        params: { classification: 'VALUE', acknowledged: false },
      })
    })

    it('acknowledges alert', async () => {
      const mockResponse = { data: { id: '1', acknowledged: true } }
      mockAxiosInstance.post.mockResolvedValue(mockResponse)

      const result = await api.alerts.acknowledge('1')

      expect(mockAxiosInstance.post).toHaveBeenCalledWith('/alerts/1/acknowledge')
      expect(result).toEqual(mockResponse.data)
    })

    it('bulk acknowledges alerts', async () => {
      const mockResponse = { data: { acknowledged_count: 2 } }
      mockAxiosInstance.post.mockResolvedValue(mockResponse)

      const result = await api.alerts.bulkAcknowledge(['1', '2'])

      expect(mockAxiosInstance.post).toHaveBeenCalledWith('/alerts/bulk-acknowledge', {
        alert_ids: ['1', '2'],
      })
      expect(result).toEqual(mockResponse.data)
    })

    it('gets unacknowledged count', async () => {
      const mockResponse = { data: { count: 5 } }
      mockAxiosInstance.get.mockResolvedValue(mockResponse)

      const result = await api.alerts.getUnacknowledgedCount()

      expect(mockAxiosInstance.get).toHaveBeenCalledWith('/alerts/unacknowledged/count')
      expect(result).toEqual(mockResponse.data)
    })
  })

  describe('Odds API', () => {
    it('fetches odds for match', async () => {
      const mockResponse = {
        data: { items: [], total: 0, page: 1, page_size: 20 },
      }
      mockAxiosInstance.get.mockResolvedValue(mockResponse)

      await api.odds.list({ match_id: '1' })

      expect(mockAxiosInstance.get).toHaveBeenCalledWith('/odds', {
        params: { match_id: '1' },
      })
    })

    it('fetches odds history', async () => {
      const mockResponse = { data: [] }
      mockAxiosInstance.get.mockResolvedValue(mockResponse)

      const result = await api.odds.getHistory('1')

      expect(mockAxiosInstance.get).toHaveBeenCalledWith('/odds/match/1/history')
      expect(result).toEqual(mockResponse.data)
    })
  })

  describe('Backtesting API', () => {
    it('fetches backtest runs', async () => {
      const mockResponse = {
        data: { items: [], total: 0, page: 1, page_size: 20 },
      }
      mockAxiosInstance.get.mockResolvedValue(mockResponse)

      await api.backtest.list()

      expect(mockAxiosInstance.get).toHaveBeenCalledWith('/backtest/runs')
    })

    it('creates backtest run', async () => {
      const mockResponse = { data: { id: '1', status: 'PENDING' } }
      mockAxiosInstance.post.mockResolvedValue(mockResponse)

      const result = await api.backtest.create({
        sport: 'volleyball',
        start_date: '2024-01-01',
        end_date: '2024-12-31',
      })

      expect(mockAxiosInstance.post).toHaveBeenCalledWith('/backtest/runs', {
        sport: 'volleyball',
        start_date: '2024-01-01',
        end_date: '2024-12-31',
      })
      expect(result).toEqual(mockResponse.data)
    })
  })

  describe('Error Handling', () => {
    it('handles 401 error and attempts token refresh', async () => {
      const mockResponse = {
        data: { access_token: 'new-token', refresh_token: 'new-refresh' },
      }
      mockAxiosInstance.post.mockResolvedValue(mockResponse)
      mockAxiosInstance.get
        .mockRejectedValueOnce({ response: { status: 401 } })
        .mockResolvedValueOnce({ data: { id: '1' } })

      localStorage.setItem('refresh_token', 'old-refresh')

      await api.matches.get('1')

      expect(mockAxiosInstance.post).toHaveBeenCalledWith('/auth/refresh', {
        refresh_token: 'old-refresh',
      })
    })

    it('logs out on refresh token failure', async () => {
      mockAxiosInstance.post.mockRejectedValue({ response: { status: 401 } })
      localStorage.setItem('refresh_token', 'old-refresh')

      await api.matches.get('1')

      expect(localStorage.getItem('access_token')).toBeNull()
    })
  })
})