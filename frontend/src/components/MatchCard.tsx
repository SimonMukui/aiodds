// import { formatDistanceToNow } from 'date-fns' // unused import

interface MatchCardProps {
  match: any
  compact?: boolean
  onClick?: (id: string) => void
}

export function MatchCard({ match, compact = false, onClick }: MatchCardProps) {
  const isLive = match.status === 'live'
  const homeTeam = match.home_team
  const awayTeam = match.away_team
  const sport = match.sport

  const getSportIcon = () => {
    switch (sport) {
      case 'volleyball': return '🏐'
      case 'basketball': return '🏀'
      case 'cricket': return '🏏'
      default: return '⚽'
    }
  }

  const getSetScore = () => {
    if (match.home_sets_won !== undefined && match.away_sets_won !== undefined) {
      return `${match.home_sets_won} - ${match.away_sets_won}`
    }
    return `${match.home_score} - ${match.away_score}`
  }

  if (compact) {
    return (
      <div className="flex items-center gap-3 p-3 rounded-lg border border-gray-200 dark:border-gray-700 hover:bg-gray-50 dark:hover:bg-gray-700/50 transition-colors">
        <span className="text-xl">{getSportIcon()}</span>
        <div className="flex-1 min-w-0">
          <p className="text-sm font-medium text-gray-900 dark:text-white truncate">
            {homeTeam?.name} vs {awayTeam?.name}
          </p>
          <p className="text-xs text-gray-500 dark:text-gray-400">
            {match.competition?.name} • {getSetScore()}
          </p>
        </div>
        <div className="flex items-center gap-2">
          {isLive && (
            <span className="badge badge-danger">LIVE</span>
          )}
          <span className="text-sm font-mono font-medium text-gray-900 dark:text-white">
            {getSetScore()}
          </span>
        </div>
      </div>
    )
  }

  const handleClick = (e: React.MouseEvent) => {
    if (onClick) onClick(match.id)
  }

  return (
    <div className="card" data-testid="match-card" onClick={handleClick}>
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2">
          <span className="text-2xl">{getSportIcon()}</span>
          <div>
            <h3 className="font-semibold text-gray-900 dark:text-white">
              {homeTeam?.name} vs {awayTeam?.name}
            </h3>
            <p className="text-sm text-gray-500 dark:text-gray-400">
              {match.competition?.name}
            </p>
          </div>
        </div>
        <div className="flex items-center gap-2">
          {isLive && (
            <span className="badge badge-danger flex items-center gap-1">
              <span className="relative flex h-1.5 w-1.5">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-red-400 opacity-75"></span>
                <span className="relative inline-flex rounded-full h-1.5 w-1.5 bg-red-500"></span>
              </span>
              LIVE
            </span>
          )}
        </div>
      </div>

      <div className="grid grid-cols-3 gap-4">
        <div className="text-center">
          <p className="text-2xl font-bold text-gray-900 dark:text-white">{match.home_score}</p>
          <p className="text-sm text-gray-500 dark:text-gray-400">{homeTeam?.short_name || homeTeam?.name}</p>
        </div>
        <div className="text-center">
          <p className="text-2xl font-bold text-gray-900 dark:text-white">{getSetScore()}</p>
          <p className="text-sm text-gray-500 dark:text-gray-400">
            {match.current_period ? `Set ${match.current_period}` : 'Pre-match'}
          </p>
        </div>
        <div className="text-center">
          <p className="text-2xl font-bold text-gray-900 dark:text-white">{match.away_score}</p>
          <p className="text-sm text-gray-500 dark:text-gray-400">{awayTeam?.short_name || awayTeam?.name}</p>
        </div>
      </div>

      {match.match_data && Object.keys(match.match_data).length > 0 && (
        <div className="mt-4 pt-4 border-t border-gray-200 dark:border-gray-700">
          <div className="grid grid-cols-2 gap-4 text-sm">
            <div>
              <p className="text-gray-500 dark:text-gray-400">Home</p>
              <p className="font-medium">{match.match_data.home_side_out_pct ? `${(match.match_data.home_side_out_pct * 100).toFixed(0)}% Side-out` : 'N/A'}</p>
            </div>
            <div>
              <p className="text-gray-500 dark:text-gray-400">Away</p>
              <p className="font-medium">{match.match_data.away_side_out_pct ? `${(match.match_data.away_side_out_pct * 100).toFixed(0)}% Side-out` : 'N/A'}</p>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}