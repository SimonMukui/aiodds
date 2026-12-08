import { vi, describe, it, expect, beforeEach, afterEach } from 'vitest'
import { wsService, useMatchWebSocket, useGlobalWebSocket } from './websocket'

// Mock WebSocket globally
class MockWebSocket {
  static CONNECTING = 0
  static OPEN = 1
  static CLOSING = 2
  static CLOSED = 3

  readyState = MockWebSocket.CONNECTING
  onopen: (() => void) | null = null
  onmessage: ((event: MessageEvent) => void) | null = null
  onerror: ((event: Event) => void) | null = null
  onclose: (() => void) | null = null
  sentMessages: string[] = []

  constructor(public url: string) {
    // Simulate async connection
    setTimeout(() => {
      this.readyState = MockWebSocket.OPEN
      this.onopen?.()
    }, 0)
  }

  send(data: string) {
    this.sentMessages.push(data)
  }

  close() {
    this.readyState = MockWebSocket.CLOSED
    this.onclose?.()
  }

  // Helper to simulate receiving a message
  simulateMessage(data: any) {
    this.onmessage?.({ data: JSON.stringify(data) } as MessageEvent)
  }

  simulateError() {
    this.onerror?.(new Event('error'))
  }
}

// Replace global WebSocket
const originalWebSocket = global.WebSocket
global.WebSocket = MockWebSocket as any

// Mock import.meta.env
vi.mock('import.meta', () => ({
  env: {
    VITE_WS_URL: 'ws://localhost:8000',
  },
}))

describe('WebSocket Service', () => {
  beforeEach(() => {
    vi.useFakeTimers()
    wsService.disconnectAll()
    vi.clearAllMocks()
  })

  afterEach(() => {
    vi.useRealTimers()
    wsService.disconnectAll()
  })

  describe('connectToMatch', () => {
    it('connects to match WebSocket', async () => {
      const connectPromise = wsService.connectToMatch('match-1')

      // Advance timers to simulate connection
      await vi.runAllTimersAsync()

      await connectPromise

      expect(wsService.isMatchConnected()).toBe(true)
    })

    it('sends subscribe message for additional matches', async () => {
      await wsService.connectToMatch('match-1')
      await vi.runAllTimersAsync()

      wsService.subscribeToMatch('match-2')

      // Find the match WebSocket and check sent messages
      const matchWs = (wsService as any).matchWs as MockWebSocket
      expect(matchWs.sentMessages).toContainEqual(
        expect.stringContaining('"type":"subscribe"')
      )
    })

    it('queues subscriptions when not connected', async () => {
      wsService.subscribeToMatch('match-1')
      wsService.subscribeToMatch('match-2')

      await wsService.connectToMatch('match-3')
      await vi.runAllTimersAsync()

      const matchWs = (wsService as any).matchWs as MockWebSocket
      // Should send subscribe for queued matches
      const subscribeMsg = matchWs.sentMessages.find(m => m.includes('subscribe'))
      expect(subscribeMsg).toBeDefined()
      expect(subscribeMsg).toContain('match-1')
      expect(subscribeMsg).toContain('match-2')
    })
  })

  describe('connectGlobal', () => {
    it('connects to global WebSocket', async () => {
      const connectPromise = wsService.connectGlobal()
      await vi.runAllTimersAsync()
      await connectPromise

      expect(wsService.isGlobalConnected()).toBe(true)
    })

    it('sends subscribe messages for opportunities and alerts', async () => {
      await wsService.connectGlobal()
      await vi.runAllTimersAsync()

      wsService.subscribeOpportunities({ sport: 'volleyball' })
      wsService.subscribeAlerts({ classification: 'VALUE' })

      const globalWs = (wsService as any).globalWs as MockWebSocket
      const oppSub = globalWs.sentMessages.find(m => m.includes('subscribe_opportunities'))
      const alertSub = globalWs.sentMessages.find(m => m.includes('subscribe_alerts'))

      expect(oppSub).toBeDefined()
      expect(alertSub).toBeDefined()
    })
  })

  describe('Message handling', () => {
    it('emits match:update on match_update message', async () => {
      const handler = vi.fn()
      wsService.on('match:update', handler)

      await wsService.connectToMatch('match-1')
      await vi.runAllTimersAsync()

      const matchWs = (wsService as any).matchWs as MockWebSocket
      matchWs.simulateMessage({
        type: 'match_update',
        match_id: 'match-1',
        timestamp: new Date().toISOString(),
        data: { score: '25-23' }
      })

      expect(handler).toHaveBeenCalledWith(
        expect.objectContaining({
          type: 'match_update',
          match_id: 'match-1',
        })
      )
    })

    it('emits opportunity:created on opportunity_created message', async () => {
      const handler = vi.fn()
      wsService.on('opportunity:created', handler)

      await wsService.connectGlobal()
      await vi.runAllTimersAsync()

      const globalWs = (wsService as any).globalWs as MockWebSocket
      globalWs.simulateMessage({
        type: 'opportunity_created',
        timestamp: new Date().toISOString(),
        data: { id: 'opp-1', edge: 0.15 }
      })

      expect(handler).toHaveBeenCalledWith(
        expect.objectContaining({
          type: 'opportunity_created',
          data: { id: 'opp-1', edge: 0.15 }
        })
      )
    })

    it('emits alert:created on alert_created message', async () => {
      const handler = vi.fn()
      wsService.on('alert:created', handler)

      await wsService.connectGlobal()
      await vi.runAllTimersAsync()

      const globalWs = (wsService as any).globalWs as MockWebSocket
      globalWs.simulateMessage({
        type: 'alert_created',
        timestamp: new Date().toISOString(),
        data: { id: 'alert-1', classification: 'VALUE' }
      })

      expect(handler).toHaveBeenCalledWith(
        expect.objectContaining({
          type: 'alert_created',
          data: { id: 'alert-1', classification: 'VALUE' }
        })
      )
    })
  })

  describe('Reconnection', () => {
    it('attempts reconnection on disconnect', async () => {
      await wsService.connectToMatch('match-1')
      await vi.runAllTimersAsync()

      const matchWs = (wsService as any).matchWs as MockWebSocket
      matchWs.simulateError()
      matchWs.onclose?.()

      // Advance timers for reconnection attempt
      await vi.runAllTimersAsync()

      // Should have attempted to reconnect
      expect((wsService as any).reconnectAttempts).toBeGreaterThan(0)
    })

    it('gives up after max reconnect attempts', async () => {
      await wsService.connectToMatch('match-1')
      await vi.runAllTimersAsync()

      const matchWs = (wsService as any).matchWs as MockWebSocket

      // Simulate max reconnect attempts
      for (let i = 0; i < 10; i++) {
        matchWs.onclose?.()
        await vi.runAllTimersAsync()
      }

      const errorHandler = vi.fn()
      wsService.on('match:reconnect_failed', errorHandler)
      matchWs.onclose?.()
      await vi.runAllTimersAsync()

      expect(errorHandler).toHaveBeenCalled()
    })
  })

  describe('Disconnect', () => {
    it('disconnects match WebSocket', async () => {
      await wsService.connectToMatch('match-1')
      await vi.runAllTimersAsync()

      wsService.disconnectMatch()

      expect(wsService.isMatchConnected()).toBe(false)
    })

    it('disconnects global WebSocket', async () => {
      await wsService.connectGlobal()
      await vi.runAllTimersAsync()

      wsService.disconnectGlobal()

      expect(wsService.isGlobalConnected()).toBe(false)
    })

    it('disconnects all', async () => {
      await wsService.connectToMatch('match-1')
      await wsService.connectGlobal()
      await vi.runAllTimersAsync()

      wsService.disconnectAll()

      expect(wsService.isMatchConnected()).toBe(false)
      expect(wsService.isGlobalConnected()).toBe(false)
    })
  })

  describe('Ping interval', () => {
    it('sends ping periodically', async () => {
      await wsService.connectToMatch('match-1')
      await vi.runAllTimersAsync()

      const matchWs = (wsService as any).matchWs as MockWebSocket
      matchWs.sentMessages = [] // Clear initial messages

      // Advance by 30 seconds
      vi.advanceTimersByTime(30000)
      await vi.runAllTimersAsync()

      const pingMsg = matchWs.sentMessages.find(m => m.includes('"type":"ping"'))
      expect(pingMsg).toBeDefined()
    })
  })
})

// Note: React hooks tests would require @testing-library/react and renderHook
// These are integration tests that would run in a React environment
describe('WebSocket Hooks (integration)', () => {
  // These tests are placeholders for when we have a full React testing setup
  it('useMatchWebSocket should be defined', () => {
    expect(useMatchWebSocket).toBeDefined()
  })

  it('useGlobalWebSocket should be defined', () => {
    expect(useGlobalWebSocket).toBeDefined()
  })
})