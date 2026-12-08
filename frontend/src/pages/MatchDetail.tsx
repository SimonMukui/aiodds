import { useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { api } from '../services/api'
import { MatchCard } from '../components/MatchCard'
import { OpportunityCard } from '../components/OpportunityCard'

export function MatchDetail() {
  const { matchId } = useParams()

  const { data: match, isLoading: matchLoading } = useQuery({
    queryKey: ['match', matchId],
    queryFn: () => api.get(`/matches/${matchId}`),
    enabled: !!matchId,
  })

  const { data: opportunities } = useQuery({
    queryKey: ['opportunities', 'match', matchId],
    queryFn: () => api.get(`/opportunities?match_id=${matchId}`),
    enabled: !!matchId,
  })

  const { data: odds } = useQuery({
    queryKey: ['odds', 'match', matchId],
    queryFn: () => api.get(`/odds?match_id=${matchId}`),
    enabled: !!matchId,
  })

  if (matchLoading) {
    return (
      <div className="card">
        <div className="flex items-center justify-center py-12">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
        </div>
      </div>
    )
  }

  if (!match) {
    return (
      <div className="card">
        <p className="text-red-600 dark:text-red-400">Match not found</p>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-white">
            {match.home_team?.name} vs {match.away_team?.name}
          </h1>
          <p className="text-gray-500 dark:text-gray-400 mt-1">
            {match.competition?.name} • {match.sport}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <span className={`badge ${
            match.status === 'live' ? 'badge-danger' :
            match.status === 'finished' ? 'badge-info' :
            'badge-warning'
          }`}>
            {match.status}
          </span>
        </div>
      </div>

      {/* Main Match Card */}
      <MatchCard match={match} />

      {/* Match Details Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Match Info */}
        <div className="lg:col-span-2 space-y-6">
          {/* Opportunities */}
          <div className="card">
            <h2 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">Opportunities</h2>
            {opportunities?.data?.length === 0 ? (
              <p className="text-center py-8 text-gray-500 dark:text-gray-400">No opportunities for this match</p>
            ) : (
              <div className="space-y-3">
                {opportunities.data.map((opp: any) => (
                  <OpportunityCard key={opp.id} opportunity={opp} />
                ))}
              </div>
            )}
          </div>

          {/* Odds History */}
          <div className="card">
            <h2 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">Odds History</h2>
            {odds?.data?.length === 0 ? (
              <p className="text-center py-8 text-gray-500 dark:text-gray-400">No odds data available</p>
            ) : (
              <div className="overflow-x-auto">
                <table className="table">
                  <thead>
                    <tr>
                      <th>Bookmaker</th>
                      <th>Market</th>
                      <th>Odds</th>
                      <th>Probability</th>
                      <th>Timestamp</th>
                    </tr>
                  </thead>
                  <tbody>
                    {odds.data.map((odd: any) => (
                      <tr key={odd.id}>
                        <td>{odd.bookmaker}</td>
                        <td>{odd.market}</td>
                        <td className="font-mono">{odd.odds}</td>
                        <td>{(odd.implied_probability * 100).toFixed(1)}%</td>
                        <td className="text-sm text-gray-500 dark:text-gray-400">
                          {new Date(odd.timestamp).toLocaleString()}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </div>

        {/* Sidebar */}
        <div className="space-y-6">
          {/* Match Metadata */}
          <div className="card">
            <h3 className="font-semibold text-gray-900 dark:text-white mb-4">Match Info</h3>
            <dl className="space-y-3 text-sm">
              <div className="flex justify-between">
                <dt className="text-gray-500 dark:text-gray-400">Scheduled Start</dt>
                <dd className="font-medium text-gray-900 dark:text-white">
                  {match.scheduled_start ? new Date(match.scheduled_start).toLocaleString() : 'TBD'}
                </dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-gray-500 dark:text-gray-400">Sport</dt>
                <dd className="font-medium text-gray-900 dark:text-white capitalize">{match.sport}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-gray-500 dark:text-gray-400">Competition</dt>
                <dd className="font-medium text-gray-900 dark:text-white">{match.competition?.name}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-gray-500 dark:text-gray-400">Venue</dt>
                <dd className="font-medium text-gray-900 dark:text-white">{match.venue || 'TBD'}</dd>
              </div>
              {match.status === 'live' && (
                <div className="flex justify-between">
                  <dt className="text-gray-500 dark:text-gray-400">Current Period</dt>
                  <dd className="font-medium text-gray-900 dark:text-white">{match.current_period ? `Set ${match.current_period}` : 'N/A'}</dd>
                </div>
              )}
            </dl>
          </div>

          {/* Team Stats */}
          <div className="card">
            <h3 className="font-semibold text-gray-900 dark:text-white mb-4">Team Ratings</h3>
            <div className="grid grid-cols-2 gap-4">
              <div className="text-center p-3 rounded-lg bg-blue-50 dark:bg-blue-900/20">
                <p className="font-medium text-gray-900 dark:text-white">{match.home_team?.name}</p>
                <p className="text-2xl font-bold text-blue-600 dark:text-blue-400">
                  {match.home_team?.rating || 'N/A'}
                </p>
                <p className="text-xs text-gray-500 dark:text-gray-400">Rating</p>
              </div>
              <div className="text-center p-3 rounded-lg bg-red-50 dark:bg-red-900/20">
                <p className="font-medium text-gray-900 dark:text-white">{match.away_team?.name}</p>
                <p className="text-2xl font-bold text-red-600 dark:text-red-400">
                  {match.away_team?.rating || 'N/A'}
                </p>
                <p className="text-xs text-gray-500 dark:text-gray-400">Rating</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}