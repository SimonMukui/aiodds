import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { api } from '../services/api'
import { formatDistanceToNow } from 'date-fns'

interface BacktestFilters {
  sport: string
  model_version: string
  status: string
  page: number
  limit: number
}

interface BacktestRun {
  id: string
  sport: string
  model_version: string
  start_date: string
  end_date: string
  status: string
  total_matches: number
  total_bets: number
  roi: number
  sharpe_ratio: number
  max_drawdown: number
  created_at: string
  completed_at: string | null
}

export function Backtesting() {
  const queryClient = useQueryClient()
  const [filters, setFilters] = useState<BacktestFilters>({
    sport: '',
    model_version: '',
    status: '',
    page: 1,
    limit: 20,
  })
  const [showRunDialog, setShowRunDialog] = useState(false)
  const [runForm, setRunForm] = useState({
    sport: 'volleyball',
    model_version: '1.0.0',
    start_date: '',
    end_date: '',
  })

  const { data, isLoading } = useQuery({
    queryKey: ['backtests', filters],
    queryFn: () => api.get('/backtests', { params: filters }),
    placeholderData: (previousData) => previousData,
  })

  const runMutation = useMutation({
    mutationFn: (data: typeof runForm) => api.post('/backtests/run', data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['backtests'] })
      setShowRunDialog(false)
    },
  })

  const handleFilterChange = (newFilters: Partial<BacktestFilters>) => {
    setFilters({ ...filters, ...newFilters, page: 1 })
  }

  const handleRunSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    runMutation.mutate(runForm)
  }

  const statusColors: Record<string, string> = {
    pending: 'badge-warning',
    running: 'badge-info',
    completed: 'badge-success',
    failed: 'badge-danger',
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Backtesting</h1>
          <p className="text-gray-500 dark:text-gray-400 mt-1">
            Historical validation of model performance
          </p>
        </div>
        <button
          onClick={() => setShowRunDialog(true)}
          className="btn-primary"
          disabled={runMutation.isPending}
        >
          {runMutation.isPending ? 'Running...' : 'Run New Backtest'}
        </button>
      </div>

      {/* Filters */}
      <div className="card">
        <div className="flex flex-wrap gap-4">
          <div className="min-w-[150px]">
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
              Sport
            </label>
            <select
              value={filters.sport}
              onChange={(e) => handleFilterChange({ sport: e.target.value })}
              className="input"
              aria-label="Sport"
            >
              <option value="">All Sports</option>
              <option value="volleyball">Volleyball</option>
              <option value="basketball">Basketball</option>
              <option value="cricket">Cricket</option>
            </select>
          </div>

          <div className="min-w-[150px]">
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
              Status
            </label>
            <select
              value={filters.status}
              onChange={(e) => handleFilterChange({ status: e.target.value })}
              className="input"
              aria-label="Status"
            >
              <option value="">All</option>
              <option value="pending">Pending</option>
              <option value="running">Running</option>
              <option value="completed">Completed</option>
              <option value="failed">Failed</option>
            </select>
          </div>

          <div className="flex items-end">
            <button
              onClick={() => setFilters({ sport: '', model_version: '', status: '', page: 1, limit: 20 })}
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
      ) : (
        <div className="card">
          {data?.data?.length === 0 ? (
            <div className="text-center py-12 text-gray-500 dark:text-gray-400">
              No backtest runs found
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="table">
                <thead>
                  <tr>
                    <th>Sport</th>
                    <th>Model Version</th>
                    <th>Period</th>
                    <th>Status</th>
                    <th>Matches</th>
                    <th>Bets</th>
                    <th>ROI</th>
                    <th>Sharpe</th>
                    <th>Max DD</th>
                    <th>Completed</th>
                  </tr>
                </thead>
                <tbody>
                  {data?.data?.map((run: BacktestRun) => (
                    <tr key={run.id}>
                      <td className="capitalize">{run.sport}</td>
                      <td className="font-mono text-sm">{run.model_version}</td>
                      <td className="text-sm">
                        {new Date(run.start_date).toLocaleDateString()} - {new Date(run.end_date).toLocaleDateString()}
                      </td>
                      <td>
                        <span className={`badge ${statusColors[run.status] || 'badge-secondary'}`}>
                          {run.status}
                        </span>
                      </td>
                      <td>{run.total_matches}</td>
                      <td>{run.total_bets}</td>
                      <td className={`font-mono font-medium ${run.roi >= 0 ? 'text-green-600 dark:text-green-400' : 'text-red-600 dark:text-red-400'}`}>
                        {run.roi >= 0 ? '+' : ''}{run.roi.toFixed(2)}%
                      </td>
                      <td className="font-mono">{run.sharpe_ratio.toFixed(2)}</td>
                      <td className="font-mono text-red-600 dark:text-red-400">{run.max_drawdown.toFixed(2)}%</td>
                      <td className="text-sm text-gray-500 dark:text-gray-400">
                        {run.completed_at ? formatDistanceToNow(new Date(run.completed_at), { addSuffix: true }) : '—'}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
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

      {/* Run Backtest Dialog */}
      {showRunDialog && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50">
          <div className="bg-white dark:bg-gray-800 rounded-xl shadow-xl max-w-md w-full mx-4">
            <div className="p-6 border-b border-gray-200 dark:border-gray-700">
              <h2 className="text-xl font-semibold text-gray-900 dark:text-white">Run New Backtest</h2>
            </div>
            <form onSubmit={handleRunSubmit} className="p-6 space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                  Sport
                </label>
                <select
                  value={runForm.sport}
                  onChange={(e) => setRunForm({ ...runForm, sport: e.target.value })}
                  className="input"
                  aria-label="Sport for backtest"
                >
                  <option value="volleyball">Volleyball</option>
                  <option value="basketball">Basketball</option>
                  <option value="cricket">Cricket</option>
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                  Model Version
                </label>
                <input
                  type="text"
                  value={runForm.model_version}
                  onChange={(e) => setRunForm({ ...runForm, model_version: e.target.value })}
                  className="input"
                  placeholder="1.0.0"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                  Start Date
                </label>
                <input
                  type="date"
                  value={runForm.start_date}
                  onChange={(e) => setRunForm({ ...runForm, start_date: e.target.value })}
                  className="input"
                  required
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                  End Date
                </label>
                <input
                  type="date"
                  value={runForm.end_date}
                  onChange={(e) => setRunForm({ ...runForm, end_date: e.target.value })}
                  className="input"
                  required
                />
              </div>

              <div className="flex justify-end gap-3 pt-4">
                <button
                  type="button"
                  onClick={() => setShowRunDialog(false)}
                  className="btn-secondary"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="btn-primary"
                  disabled={runMutation.isPending}
                >
                  {runMutation.isPending ? 'Running...' : 'Run Backtest'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}