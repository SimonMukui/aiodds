"""WebSocket service for real-time updates."""
import { EventEmitter } from 'events'

// Message types
export interface WSMessage {
  type: string
  [key: string]: any
}

export interface MatchUpdateMessage extends WSMessage {
  type: 'match_update'
  match_id: string
  timestamp: string
  data: any
}

export interface StateChangeMessage extends WSMessage {
  type: 'state_change'
  match_id: string
  timestamp: string
  data: any
}

export interface OddsUpdateMessage extends WSMessage {
  type: 'odds_update'
  match_id: string
  timestamp: string
  data: any
}

export interface OpportunityCreatedMessage extends WSMessage {
  type: 'opportunity_created'
  timestamp: string
  data: any
}

export interface OpportunityUpdatedMessage extends WSMessage {
  type: 'opportunity_updated'
  timestamp: string
  data: any
}

export interface AlertCreatedMessage extends WSMessage {
  type: 'alert_created'
  timestamp: string
  data: any
}

export interface AlertAcknowledgedMessage extends WSMessage {
  type: 'alert_acknowledged'
  alert_id: string
}

export interface ProbabilityUpdateMessage extends WSMessage {
  type: 'probability_update'
  match_id: string
  timestamp: string
  data: any
}

export interface ConnectedMessage extends WSMessage {
  type: 'connected'
  match_id?: string
  scope?: string
  message: string
}

export interface SubscribedMessage extends WSMessage {
  type: 'subscribed'
  matches?: string[]
  channel?: string
  filters?: any
}

export interface ErrorMessage extends WSMessage {
  type: 'error'
  message: string
}

export interface PongMessage extends WSMessage {
  type: 'pong'
}

type MessageHandler = (message: WSMessage) => void

interface ConnectionState {
  connected: boolean
  connecting: boolean
  error: Error | null
}

class WebSocketService extends EventEmitter {
  private matchWs: WebSocket | null = null
  private globalWs: WebSocket | null = null
  private matchSubscriptions: Set<string> = new Set()
  private reconnectAttempts = 0
  private maxReconnectAttempts = 10
  private reconnectDelay = 1000
  private maxReconnectDelay = 30000
  private pingInterval: NodeJS.Timeout | null = null

  // Connection states
  private matchState: ConnectionState = { connected: false, connecting: false, error: null }
  private globalState: ConnectionState = { connected: false, connecting: false, error: null }

  // Base URL from environment
  private baseUrl = import.meta.env.VITE_WS_URL || 'ws://localhost:8000'

  /**
   * Connect to match-specific WebSocket
   */
  connectToMatch(matchId: string, token?: string): Promise<void> {
    return new Promise((resolve, reject) => {
      if (this.matchWs?.readyState === WebSocket.OPEN) {
        // Already connected, just subscribe to new match
        this.subscribeToMatch(matchId)
        resolve()
        return
      }

      this.matchState.connecting = true
      this.matchState.error = null

      const url = `${this.baseUrl}/api/v1/ws/matches/${matchId}${token ? `?token=${token}` : ''}`
      this.matchWs = new WebSocket(url)

      this.matchWs.onopen = () => {
        this.matchState.connected = true
        this.matchState.connecting = false
        this.reconnectAttempts = 0
        this.startPingInterval()
        this.emit('match:connected', { matchId })
        resolve()
      }

      this.matchWs.onmessage = (event) => {
        try {
          const message = JSON.parse(event.data) as WSMessage
          this.handleMatchMessage(message)
        } catch (e) {
          console.error('Failed to parse WebSocket message:', e)
        }
      }

      this.matchWs.onerror = (error) => {
        this.matchState.error = new Error('WebSocket error')
        this.emit('match:error', { matchId, error })
      }

      this.matchWs.onclose = () => {
        this.matchState.connected = false
        this.matchState.connecting = false
        this.stopPingInterval()
        this.emit('match:disconnected', { matchId })
        this.attemptMatchReconnect(matchId, token)
      }
    })
  }

  /**
   * Connect to global WebSocket for opportunities/alerts
   */
  connectGlobal(token?: string): Promise<void> {
    return new Promise((resolve, reject) => {
      if (this.globalWs?.readyState === WebSocket.OPEN) {
        resolve()
        return
      }

      this.globalState.connecting = true
      this.globalState.error = null

      const url = `${this.baseUrl}/api/v1/ws/global${token ? `?token=${token}` : ''}`
      this.globalWs = new WebSocket(url)

      this.globalWs.onopen = () => {
        this.globalState.connected = true
        this.globalState.connecting = false
        this.reconnectAttempts = 0
        this.emit('global:connected', {})
        resolve()
      }

      this.globalWs.onmessage = (event) => {
        try {
          const message = JSON.parse(event.data) as WSMessage
          this.handleGlobalMessage(message)
        } catch (e) {
          console.error('Failed to parse global WebSocket message:', e)
        }
      }

      this.globalWs.onerror = (error) => {
        this.globalState.error = new Error('Global WebSocket error')
        this.emit('global:error', { error })
      }

      this.globalWs.onclose = () => {
        this.globalState.connected = false
        this.globalState.connecting = false
        this.emit('global:disconnected', {})
        this.attemptGlobalReconnect(token)
      }
    })
  }

  /**
   * Subscribe to additional matches on existing connection
   */
  subscribeToMatch(matchId: string): void {
    if (this.matchWs?.readyState === WebSocket.OPEN) {
      this.matchWs.send(JSON.stringify({ type: 'subscribe', matches: [matchId] }))
      this.matchSubscriptions.add(matchId)
    } else {
      // Queue for when connected
      this.matchSubscriptions.add(matchId)
    }
  }

  /**
   * Unsubscribe from a match
   */
  unsubscribeFromMatch(matchId: string): void {
    if (this.matchWs?.readyState === WebSocket.OPEN) {
      this.matchWs.send(JSON.stringify({ type: 'unsubscribe', matches: [matchId] }))
    }
    this.matchSubscriptions.delete(matchId)
  }

  /**
   * Subscribe to opportunities channel
   */
  subscribeOpportunities(filters?: any): void {
    if (this.globalWs?.readyState === WebSocket.OPEN) {
      this.globalWs.send(JSON.stringify({ type: 'subscribe_opportunities', filters }))
    }
  }

  /**
   * Subscribe to alerts channel
   */
  subscribeAlerts(filters?: any): void {
    if (this.globalWs?.readyState === WebSocket.OPEN) {
      this.globalWs.send(JSON.stringify({ type: 'subscribe_alerts', filters }))
    }
  }

  /**
   * Send ping to keep connection alive
   */
  private startPingInterval(): void {
    this.stopPingInterval()
    this.pingInterval = setInterval(() => {
      if (this.matchWs?.readyState === WebSocket.OPEN) {
        this.matchWs.send(JSON.stringify({ type: 'ping' }))
      }
      if (this.globalWs?.readyState === WebSocket.OPEN) {
        this.globalWs.send(JSON.stringify({ type: 'ping' }))
      }
    }, 30000) // Ping every 30 seconds
  }

  private stopPingInterval(): void {
    if (this.pingInterval) {
      clearInterval(this.pingInterval)
      this.pingInterval = null
    }
  }

  /**
   * Attempt to reconnect to match WebSocket
   */
  private attemptMatchReconnect(matchId: string, token?: string): void {
    if (this.reconnectAttempts >= this.maxReconnectAttempts) {
      this.matchState.error = new Error('Max reconnection attempts reached')
      this.emit('match:reconnect_failed', { matchId })
      return
    }

    const delay = Math.min(
      this.reconnectDelay * Math.pow(2, this.reconnectAttempts),
      this.maxReconnectDelay
    )

    this.reconnectAttempts++
    setTimeout(() => {
      this.connectToMatch(matchId, token).catch(() => {
        // Reconnect will be attempted again in onclose
      })
    }, delay)
  }

  /**
   * Attempt to reconnect to global WebSocket
   */
  private attemptGlobalReconnect(token?: string): void {
    if (this.reconnectAttempts >= this.maxReconnectAttempts) {
      this.globalState.error = new Error('Max reconnection attempts reached')
      this.emit('global:reconnect_failed', {})
      return
    }

    const delay = Math.min(
      this.reconnectDelay * Math.pow(2, this.reconnectAttempts),
      this.maxReconnectDelay
    )

    this.reconnectAttempts++
    setTimeout(() => {
      this.connectGlobal(token).catch(() => {
        // Reconnect will be attempted again in onclose
      })
    }, delay)
  }

  /**
   * Handle incoming match messages
   */
  private handleMatchMessage(message: WSMessage): void {
    switch (message.type) {
      case 'connected':
        // Resubscribe to queued matches
        this.matchSubscriptions.forEach(matchId => {
          this.subscribeToMatch(matchId)
        })
        break
      case 'subscribed':
        this.emit('match:subscribed', message)
        break
      case 'unsubscribed':
        this.emit('match:unsubscribed', message)
        break
      case 'match_update':
        this.emit('match:update', message as MatchUpdateMessage)
        break
      case 'state_change':
        this.emit('match:state_change', message as StateChangeMessage)
        break
      case 'odds_update':
        this.emit('match:odds_update', message as OddsUpdateMessage)
        break
      case 'probability_update':
        this.emit('match:probability_update', message as ProbabilityUpdateMessage)
        break
      case 'pong':
        // Connection alive
        break
      case 'error':
        this.emit('match:error', message as ErrorMessage)
        break
    }
  }

  /**
   * Handle incoming global messages
   */
  private handleGlobalMessage(message: WSMessage): void {
    switch (message.type) {
      case 'connected':
        break
      case 'subscribed':
        this.emit('global:subscribed', message)
        break
      case 'opportunity_created':
        this.emit('opportunity:created', message as OpportunityCreatedMessage)
        break
      case 'opportunity_updated':
        this.emit('opportunity:updated', message as OpportunityUpdatedMessage)
        break
      case 'alert_created':
        this.emit('alert:created', message as AlertCreatedMessage)
        break
      case 'alert_acknowledged':
        this.emit('alert:acknowledged', message as AlertAcknowledgedMessage)
        break
      case 'pong':
        break
      case 'error':
        this.emit('global:error', message as ErrorMessage)
        break
    }
  }

  /**
   * Disconnect match WebSocket
   */
  disconnectMatch(): void {
    this.matchSubscriptions.clear()
    if (this.matchWs) {
      this.matchWs.close()
      this.matchWs = null
    }
    this.matchState = { connected: false, connecting: false, error: null }
    this.stopPingInterval()
  }

  /**
   * Disconnect global WebSocket
   */
  disconnectGlobal(): void {
    if (this.globalWs) {
      this.globalWs.close()
      this.globalWs = null
    }
    this.globalState = { connected: false, connecting: false, error: null }
  }

  /**
   * Disconnect all
   */
  disconnectAll(): void {
    this.disconnectMatch()
    this.disconnectGlobal()
  }

  /**
   * Get connection state
   */
  getMatchState(): ConnectionState {
    return { ...this.matchState }
  }

  getGlobalState(): ConnectionState {
    return { ...this.globalState }
  }

  isMatchConnected(): boolean {
    return this.matchState.connected
  }

  isGlobalConnected(): boolean {
    return this.globalState.connected
  }
}

// Singleton instance
export const wsService = new WebSocketService()

// React hooks
import { useEffect, useState, useCallback } from 'react'

export function useMatchWebSocket(matchId: string | null, token?: string) {
  const [connected, setConnected] = useState(false)
  const [lastMessage, setLastMessage] = useState<WSMessage | null>(null)
  const [error, setError] = useState<Error | null>(null)

  useEffect(() => {
    if (!matchId) return

    const handleConnected = () => setConnected(true)
    const handleDisconnected = () => setConnected(false)
    const handleMessage = (msg: WSMessage) => setLastMessage(msg)
    const handleError = (err: { error: Error }) => setError(err.error)

    wsService.on('match:connected', handleConnected)
    wsService.on('match:disconnected', handleDisconnected)
    wsService.on('match:update', handleMessage)
    wsService.on('match:state_change', handleMessage)
    wsService.on('match:odds_update', handleMessage)
    wsService.on('match:probability_update', handleMessage)
    wsService.on('match:error', handleError)

    wsService.connectToMatch(matchId, token).catch(() => {
      // Error handled by event
    })

    return () => {
      wsService.off('match:connected', handleConnected)
      wsService.off('match:disconnected', handleDisconnected)
      wsService.off('match:update', handleMessage)
      wsService.off('match:state_change', handleMessage)
      wsService.off('match:odds_update', handleMessage)
      wsService.off('match:probability_update', handleMessage)
      wsService.off('match:error', handleError)
      wsService.unsubscribeFromMatch(matchId)
    }
  }, [matchId, token])

  return { connected, lastMessage, error }
}

export function useGlobalWebSocket(token?: string) {
  const [connected, setConnected] = useState(false)
  const [opportunities, setOpportunities] = useState<any[]>([])
  const [alerts, setAlerts] = useState<any[]>([])
  const [error, setError] = useState<Error | null>(null)

  useEffect(() => {
    const handleConnected = () => setConnected(true)
    const handleDisconnected = () => setConnected(false)
    const handleOppCreated = (msg: OpportunityCreatedMessage) => {
      setOpportunities(prev => [msg.data, ...prev.slice(0, 49)]) // Keep last 50
    }
    const handleOppUpdated = (msg: OpportunityUpdatedMessage) => {
      setOpportunities(prev => prev.map(o => o.id === msg.data.id ? msg.data : o))
    }
    const handleAlertCreated = (msg: AlertCreatedMessage) => {
      setAlerts(prev => [msg.data, ...prev.slice(0, 99)]) // Keep last 100
    }
    const handleAlertAcknowledged = (msg: AlertAcknowledgedMessage) => {
      setAlerts(prev => prev.map(a => a.id === msg.alert_id ? { ...a, acknowledged: true } : a))
    }
    const handleError = (err: { error: Error }) => setError(err.error)

    wsService.on('global:connected', handleConnected)
    wsService.on('global:disconnected', handleDisconnected)
    wsService.on('opportunity:created', handleOppCreated)
    wsService.on('opportunity:updated', handleOppUpdated)
    wsService.on('alert:created', handleAlertCreated)
    wsService.on('alert:acknowledged', handleAlertAcknowledged)
    wsService.on('global:error', handleError)

    wsService.connectGlobal(token).catch(() => {
      // Error handled by event
    })

    return () => {
      wsService.off('global:connected', handleConnected)
      wsService.off('global:disconnected', handleDisconnected)
      wsService.off('opportunity:created', handleOppCreated)
      wsService.off('opportunity:updated', handleOppUpdated)
      wsService.off('alert:created', handleAlertCreated)
      wsService.off('alert:acknowledged', handleAlertAcknowledged)
      wsService.off('global:error', handleError)
    }
  }, [token])

  return { connected, opportunities, alerts, error }
}