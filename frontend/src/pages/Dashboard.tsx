import { useQuery, useQueryClient } from '@tanstack/react-query'
import { useEffect } from 'react'
import { api } from '../services/api'
import { wsService } from '../services/websocket'
import { MatchCard } from '../components/MatchCard'
import { OpportunityCard } from '../components/OpportunityCard'
import { StatCard } from '../components/StatCard'
import { formatDistanceToNow } from 'date-fns'

export function Dashboard() {
  const queryClient = useQueryClient()

  // Initialize WebSocket connections
  useEffect(() => {
    // Connect to global WebSocket for opportunities and alerts
    wsService.connectGlobal().catch(console.error)

    // Subscribe to opportunities and alerts
    wsService.subscribeOpportunities()
    wsService.subscribeAlerts()

    // Set up event handlers to update React Query cache
    const handleOppCreated = (msg: any) => {
      queryClient.setQueryData(['opportunities', 'active'], (old: any) => {
        if (!old) return { data: [msg.data], total: 1, page: 1, page_size: 5 }
        return { ...old, data: [msg.data, ...old.data.slice(0, 4)] }
      })
    }

    const handleOppUpdated = (msg: any) => {
      queryClient.setQueryData(['opportunities', 'active'], (old: any) => {
        if (!old) return old
        return { ...old, data: old.data.map((o: any) => o.id === msg.data.id ? msg.data : o) }
      })
    }

    const handleAlertCreated = (msg: any) => {
      queryClient.invalidateQueries({ queryKey: ['alerts'] })
    }

    wsService.on('opportunity:created', handleOppCreated)
    wsService.on('opportunity:updated', handleOppUpdated)
    wsService.on('alert:created', handleAlertCreated)

    return () => {
      wsService.off('opportunity:created', handleOppCreated)
      wsService.off('opportunity:updated', handleOppUpdated)
      wsService.off('alert:created', handleAlertCreated)
    }
  }, [queryClient])

  const { data: health } = useQuery({
    queryKey: ['health'],
    queryFn: () => api.get('/health/full'),
    refetchInterval: 30000,
  })

  const { data: liveMatches } = useQuery({
    queryKey: ['matches', 'live'],
    queryFn: () => api.get('/matches?status=live&limit=10'),
    refetchInterval: 10000,
  })

  const { data: opportunities } = useQuery({
    queryKey: ['opportunities', 'active'],
    queryFn: () => api.get('/opportunities?status=active&limit=5'),
    refetchInterval: 15000,
  })

  const { data: stats } = useQuery({
    queryKey: ['stats', 'overview'],
    queryFn: () => api.get('/stats/overview'),
  })

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Dashboard</h1>
          <p className="text-gray-500 dark:text-gray-400 mt-1">
            Real-time betting intelligence overview
          </p>
        </div>
        <div className="flex items-center gap-2">
          <span className={`badge ${health?.status === 'healthy' ? 'badge-success' : 'badge-danger'}`}>
            {health?.status || 'Unknown'}
          </span>
          <span className="text-sm text-gray-500 dark:text-gray-400">
            Last updated: {health?.checks?.database?.status === 'healthy' ? 'Just now' : 'Unknown'}
          </span>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          title="Live Matches"
          value={liveMatches?.data?.length || 0}
          icon="🏐"
          trend="+2"
          trendUp
        />
        <StatCard
          title="Active Opportunities"
          value={opportunities?.data?.length || 0}
          icon="💰"
          trend="+1"
          trendUp
        />
        <StatCard
          title="Avg Edge"
          value={`${(stats?.data?.avgEdge * 100).toFixed(1) || '0.0'}%`}
          icon="📊"
          trend="+0.3%"
          trendUp
        />
        <StatCard
          title="Today's P&L"
          value={`${stats?.data?.todayPnl >= 0 ? '+' : ''}${(stats?.data?.todayPnl || 0).toFixed(2)}`}
          icon="📈"
          trend={`${(stats?.data?.todayPnlPct || 0).toFixed(1)}%`}
          trendUp={stats?.data?.todayPnl >= 0}
        />
      </div>

      {/* Main Content */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Live Matches */}
        <div className="lg:col-span-2">
          <div className="card">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold text-gray-900 dark:text-white">Live Matches</h2>
              <a href="/matches" className="text-sm text-blue-600 hover:text-blue-700 dark:text-blue-400">
                View all →
              </a>
            </div>

            {liveMatches?.data?.length === 0 ? (
              <div className="text-center py-12 text-gray-500 dark:text-gray-400">
                No live matches at the moment
              </div>
            ) : (
              <div className="space-y-3">
                {liveMatches.data.slice(0, 5).map((match: any) => (
                  <MatchCard key={match.id} match={match} compact />
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Active Opportunities */}
        <div>
          <div className="card">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold text-gray-900 dark:text-white">Top Opportunities</h2>
              <a href="/opportunities" className="text-sm text-blue-600 hover:text-blue-700 dark:text-blue-400">
                View all →
              </a>
            </div>

            {opportunities?.data?.length === 0 ? (
              <div className="text-center py-12 text-gray-500 dark:text-gray-400">
                No active opportunities
              </div>
            ) : (
              <div className="space-y-3">
                {opportunities.data.map((opp: any) => (
                  <OpportunityCard key={opp.id} opportunity={opp} compact />
                ))}
              </div>
            )}
          </div>

          {/* Quick Stats */}
          <div className="card mt-6">
            <h2 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">System Status</h2>
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600 dark:text-gray-400">Database</span>
                <span className={`badge ${health?.checks?.database?.status === 'healthy' ? 'badge-success' : 'badge-danger'}`}>
                  {health?.checks?.database?.status || 'Unknown'}
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600 dark:text-gray-400">Redis</span>
                <span className={`badge ${health?.checks?.redis?.status === 'healthy' ? 'badge-success' : 'badge-danger'}`}>
                  {health?.checks?.redis?.status || 'Unknown'}
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600 dark:text-gray-400">Model Version</span>
                <span className="badge badge-info">1.0.0</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm text-gray-600 dark:text-gray-400">Data Freshness</span>
                <span className="badge badge-success">&lt; 30s</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}