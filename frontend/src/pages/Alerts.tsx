import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { api } from '../services/api'
import { formatDistanceToNow } from 'date-fns'

interface AlertFilters {
  classification: string
  severity: string
  acknowledged: string
  page: number
  limit: number
}

export function Alerts() {
  const [filters, setFilters] = useState<AlertFilters>({
    classification: '',
    severity: '',
    acknowledged: '',
    page: 1,
    limit: 20,
  })

  const { data, isLoading, error } = useQuery({
    queryKey: ['alerts', filters],
    queryFn: () => api.get('/alerts', { params: filters }),
    placeholderData: (previousData) => previousData,
    refetchInterval: 10000,
  })

  const handleFilterChange = (newFilters: Partial<AlertFilters>) => {
    setFilters({ ...filters, ...newFilters, page: 1 })
  }

  const classificationColors: Record<string, string> = {
    value: 'badge-success',
    danger: 'badge-danger',
    sharp_movement: 'badge-warning',
    wicket_shock: 'badge-info',
    set_shock: 'badge-warning',
    game_shock: 'badge-warning',
  }

  const severityColors: Record<string, string> = {
    low: 'badge-secondary',
    medium: 'badge-warning',
    high: 'badge-danger',
    critical: 'badge-danger',
  }

  const acknowledgeAlert = async (alertId: string) => {
    try {
      await api.post(`/alerts/${alertId}/acknowledge`)
      // Refetch will happen automatically via react-query
    } catch (err) {
      console.error('Failed to acknowledge alert:', err)
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Alerts</h1>
          <p className="text-gray-500 dark:text-gray-400 mt-1">
            System alerts and notifications for value opportunities
          </p>
        </div>
      </div>

      <div className="card" data-testid="alerts-card">
        <div className="flex flex-wrap gap-4">
          <div className="min-w-[180px]">
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
              Classification
            </label>
            <select
              value={filters.classification}
              onChange={(e) => handleFilterChange({ classification: e.target.value })}
              className="input"
              aria-label="Classification"
            >
              <option value="">All Types</option>
              <option value="value">Value</option>
              <option value="danger">Danger</option>
              <option value="sharp_movement">Sharp Movement</option>
              <option value="wicket_shock">Wicket Shock</option>
              <option value="set_shock">Set Shock</option>
              <option value="game_shock">Game Shock</option>
            </select>
          </div>

          <div className="min-w-[150px]">
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
              Severity
            </label>
            <select
              value={filters.severity}
              onChange={(e) => handleFilterChange({ severity: e.target.value })}
              className="input"
              aria-label="Severity"
            >
              <option value="">All</option>
              <option value="low">Low</option>
              <option value="medium">Medium</option>
              <option value="high">High</option>
              <option value="critical">Critical</option>
            </select>
          </div>

          <div className="min-w-[150px]">
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
              Acknowledged
            </label>
            <select
              value={filters.acknowledged}
              onChange={(e) => handleFilterChange({ acknowledged: e.target.value })}
              className="input"
              aria-label="Acknowledged"
            >
              <option value="">All</option>
              <option value="true">Yes</option>
              <option value="false">No</option>
            </select>
          </div>

          <div className="flex items-end">
            <button
              onClick={() => setFilters({ classification: '', severity: '', acknowledged: '', page: 1, limit: 20 })}
              className="btn-secondary"
            >
              Clear Filters
            </button>
          </div>
        </div>
      </div>

      {isLoading ? (
        <div className="card">
          <div className="flex items-center justify-center py-12">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
          </div>
        </div>
      ) : error ? (
        <div className="card">
          <p className="text-red-600 dark:text-red-400">Error loading alerts</p>
        </div>
      ) : (
        <div className="card">
          {data?.data?.length === 0 ? (
            <div className="text-center py-12 text-gray-500 dark:text-gray-400">
              No alerts found
            </div>
          ) : (
            <div className="space-y-3">
              {data?.data?.map((alert: any) => (
                <div
                  key={alert.id}
                  className={`p-4 rounded-lg border ${
                    alert.acknowledged ? 'bg-gray-50 dark:bg-gray-700/30' : 'bg-yellow-50 dark:bg-yellow-900/20 border-yellow-200 dark:border-yellow-800'
                  }`}
                >
                  <div className="flex items-start justify-between gap-4">
                    <div className="flex-1">
                      <div className="flex items-center gap-2 mb-2">
                        <span className={`badge ${classificationColors[alert.classification] || 'badge-info'}`}>
                          {alert.classification.replace('_', ' ')}
                        </span>
                        <span className={`badge ${severityColors[alert.severity] || 'badge-secondary'}`}>
                          {alert.severity}
                        </span>
                        {alert.acknowledged && (
                          <span className="badge badge-secondary">Acknowledged</span>
                        )}
                      </div>
                      <p className="font-medium text-gray-900 dark:text-white mb-1">
                        {alert.title}
                      </p>
                      <p className="text-sm text-gray-600 dark:text-gray-400 mb-2">
                        {alert.message}
                      </p>
                      <div className="flex items-center gap-4 text-xs text-gray-500 dark:text-gray-400">
                        <span>
                          Match: {alert.match?.home_team?.name} vs {alert.match?.away_team?.name}
                        </span>
                        <span>
                          {alert.opportunity?.market} @ {alert.opportunity?.odds}
                        </span>
                        <span>
                          Edge: +{(alert.opportunity?.edge * 100).toFixed(1)}%
                        </span>
                        <span>
                          {formatDistanceToNow(new Date(alert.created_at), { addSuffix: true })}
                        </span>
                      </div>
                    </div>
                    <div className="flex items-center gap-2 shrink-0">
                      {!alert.acknowledged && (
                        <button
                          onClick={() => acknowledgeAlert(alert.id)}
                          className="btn-secondary btn-sm"
                        >
                          Acknowledge
                        </button>
                      )}
                      <button className="btn-secondary btn-sm">
                        View Details
                      </button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}

          {/* Pagination */}
          {data && data.pagination && data.pagination.total_pages > 1 && (
            <div className="flex items-center justify-between mt-4 pt-4 border-t border-gray-200 dark:border-gray-700">
              <p className="text-sm text-gray-500 dark:text-gray-400">
                Page {data.pagination.page} of {data.pagination.total_pages} ({data.pagination.total} total)
              </p>
              <div className="flex gap-2">
                <button
                  className="btn-secondary"
                  disabled={data.pagination.page === 1}
                  onClick={() => setFilters({ ...filters, page: filters.page - 1 })}
                >
                  Previous
                </button>
                <button
                  className="btn-secondary"
                  disabled={data.pagination.page === data.pagination.total_pages}
                  onClick={() => setFilters({ ...filters, page: filters.page + 1 })}
                >
                  Next
                </button>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}