import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { api } from '../services/api'
import { OpportunityCard } from '../components/OpportunityCard'

interface OpportunityFilters {
  status: string
  sport: string
  classification: string
  page: number
  limit: number
}

export function Opportunities() {
  const [filters, setFilters] = useState<OpportunityFilters>({
    status: 'active',
    sport: '',
    classification: '',
    page: 1,
    limit: 20,
  })

  const { data, isLoading, error } = useQuery({
    queryKey: ['opportunities', filters],
    queryFn: () => api.get('/opportunities', { params: filters }),
    placeholderData: (previousData) => previousData,
  })

  const handleFilterChange = (newFilters: Partial<OpportunityFilters>) => {
    setFilters({ ...filters, ...newFilters, page: 1 })
  }

  const classificationColors: Record<string, string> = {
    value: 'badge-success',
    danger: 'badge-danger',
    sharp_movement: 'badge-warning',
    wicket_shock: 'badge-info',
    set_shock: 'badge-warning',
    game_shock: 'badge-warning',
    momentum: 'badge-secondary',
  }

  const statusColors: Record<string, string> = {
    detected: 'badge-info',
    active: 'badge-success',
    strengthening: 'badge-success',
    weakening: 'badge-warning',
    expired: 'badge-danger',
    invalidated: 'badge-danger',
    resolved: 'badge-info',
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Opportunities</h1>
          <p className="text-gray-500 dark:text-gray-400 mt-1">
            Value betting opportunities detected by our models
          </p>
        </div>
      </div>

      <div className="card" role="article" aria-label="Card">
        <div className="flex flex-wrap gap-4">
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
              <option value=""></option>
              <option value="active">Active</option>
              <option value="detected">Detected</option>
              <option value="strengthening">Strengthening</option>
              <option value="weakening">Weakening</option>
              <option value="expired">Expired</option>
              <option value="invalidated">Invalidated</option>
              <option value="resolved">Resolved</option>
            </select>
          </div>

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
              <option value=""></option>
              <option value="volleyball">Volleyball</option>
              <option value="basketball">Basketball</option>
              <option value="cricket">Cricket</option>
              <option value="soccer">Soccer</option>
            </select>
          </div>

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
              <option value=""></option>
              <option value="value">Value</option>
              <option value="danger">Danger</option>
              <option value="sharp_movement">Sharp Movement</option>
              <option value="wicket_shock">Wicket Shock</option>
              <option value="set_shock">Set Shock</option>
              <option value="game_shock">Game Shock</option>
              <option value="momentum">Momentum</option>
            </select>
          </div>

          <div className="flex items-end">
            <button
              onClick={() => setFilters({ status: 'active', sport: '', classification: '', page: 1, limit: 20 })}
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
          <p className="text-red-600 dark:text-red-400">Error loading opportunities</p>
        </div>
      ) : (
        <div className="card">
          {data?.data?.length === 0 ? (
            <div className="text-center py-12 text-gray-500 dark:text-gray-400">
              No opportunities found
            </div>
          ) : (
            <div className="space-y-3">
              {data?.data?.map((opp: any) => (
                <OpportunityCard key={opp.id} opportunity={opp} />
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