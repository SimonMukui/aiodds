import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { api } from '../services/api'
import { MatchCard } from '../components/MatchCard'
import { MatchFilters } from '../components/MatchFilters'

export function Matches() {
  const [filters, setFilters] = useState({
    status: '',
    sport: '',
    search: '',
    page: 1,
    limit: 20,
  })

  const { data, isLoading, error } = useQuery({
    queryKey: ['matches', filters],
    queryFn: () => api.get('/matches', { params: filters }),
    placeholderData: (previousData) => previousData,
  })

  const handleFilterChange = (newFilters: typeof filters) => {
    setFilters({ ...newFilters, page: 1 })
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Matches</h1>
          <p className="text-gray-500 dark:text-gray-400 mt-1">
            Browse and monitor matches across all sports
          </p>
        </div>
      </div>

      <MatchFilters filters={filters} onChange={handleFilterChange} />

      {isLoading ? (
        <div className="card">
          <div className="flex items-center justify-center py-12">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
          </div>
        </div>
      ) : error ? (
        <div className="card">
          <p className="text-red-600 dark:text-red-400">Error loading matches</p>
        </div>
      ) : (
        <>
          <div className="card">
            <div className="overflow-x-auto">
              <table className="table">
                <thead>
                  <tr>
                    <th>Match</th>
                    <th>Competition</th>
                    <th>Status</th>
                    <th>Score</th>
                    <th>Time</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {data?.data?.map((match: any) => (
                    <tr key={match.id}>
                      <td>
                        <div className="flex items-center gap-3">
                          <span className="text-xl">
                            {match.sport === 'volleyball' ? '🏐' : match.sport === 'basketball' ? '🏀' : '🏏'}
                          </span>
                          <div>
                            <p className="font-medium text-gray-900 dark:text-white">
                              {match.home_team?.name} vs {match.away_team?.name}
                            </p>
                            <p className="text-sm text-gray-500 dark:text-gray-400">
                              {match.sport}
                            </p>
                          </div>
                        </div>
                      </td>
                      <td className="text-sm text-gray-600 dark:text-gray-400">
                        {match.competition?.name}
                      </td>
                      <td>
                        <span className={`badge ${
                          match.status === 'live' ? 'badge-danger' :
                          match.status === 'finished' ? 'badge-info' :
                          match.status === 'scheduled' ? 'badge-warning' :
                          'badge-secondary'
                        }`}>
                          {match.status}
                        </span>
                      </td>
                      <td className="font-mono font-medium">
                        {match.status === 'live' || match.status === 'finished'
                          ? `${match.home_score} - ${match.away_score}`
                          : '-'}
                      </td>
                      <td className="text-sm text-gray-500 dark:text-gray-400">
                        {match.scheduled_start
                          ? new Date(match.scheduled_start).toLocaleString()
                          : 'TBD'}
                      </td>
                      <td>
                        <a
                          href={`/matches/${match.id}`}
                          className="text-sm text-blue-600 hover:text-blue-700 dark:text-blue-400"
                        >
                          View
                        </a>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {data?.data?.length === 0 && (
              <div className="text-center py-12 text-gray-500 dark:text-gray-400">
                No matches found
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
        </>
      )}
    </div>
  )
}