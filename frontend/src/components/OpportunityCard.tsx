interface OpportunityCardProps {
  opportunity: any
  compact?: boolean
}

export function OpportunityCard({ opportunity, compact = false }: OpportunityCardProps) {
  const edge = opportunity.edge * 100
  const probability = opportunity.model_probability * 100
  const marketProb = opportunity.market_probability * 100
  const odds = opportunity.odds

  const classificationColors = {
    value: 'badge-success',
    danger: 'badge-danger',
    sharp_movement: 'badge-warning',
    wicket_shock: 'badge-info',
    set_shock: 'badge-warning',
    game_shock: 'badge-warning',
  }

  const statusColors = {
    detected: 'badge-info',
    active: 'badge-success',
    strengthening: 'badge-success',
    weakening: 'badge-warning',
    expired: 'badge-danger',
    invalidated: 'badge-danger',
    resolved: 'badge-info',
  }

  if (compact) {
    return (
      <div className="p-3 rounded-lg border border-gray-200 dark:border-gray-700 hover:bg-gray-50 dark:hover:bg-gray-700/50 transition-colors">
        <div className="flex items-start justify-between gap-2">
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2 mb-1">
              <span className="text-sm font-medium text-gray-900 dark:text-white">
                {opportunity.match?.home_team?.name} vs {opportunity.match?.away_team?.name}
              </span>
              <span className={`badge ${classificationColors[opportunity.classification as keyof typeof classificationColors] || 'badge-info'}`}>
                {opportunity.classification}
              </span>
            </div>
            <p className="text-xs text-gray-500 dark:text-gray-400">
              {opportunity.market} • {odds} odds
            </p>
          </div>
          <div className="text-right">
            <p className="text-lg font-bold text-green-600 dark:text-green-400">
              +{edge.toFixed(1)}%
            </p>
            <p className="text-xs text-gray-500 dark:text-gray-400">
              {probability.toFixed(0)}% vs {marketProb.toFixed(0)}%
            </p>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="card">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2">
          <span className="text-xl">{opportunity.match?.sport === 'volleyball' ? '🏐' : opportunity.match?.sport === 'basketball' ? '🏀' : '🏏'}</span>
          <div>
            <h3 className="font-semibold text-gray-900 dark:text-white">
              {opportunity.match?.home_team?.name} vs {opportunity.match?.away_team?.name}
            </h3>
            <p className="text-sm text-gray-500 dark:text-gray-400">
              {opportunity.match?.competition?.name}
            </p>
          </div>
        </div>
        <div className="flex items-center gap-2">
          <span className={`badge ${classificationColors[opportunity.classification as keyof typeof classificationColors] || 'badge-info'}`}>
            {opportunity.classification}
          </span>
          <span className={`badge ${statusColors[opportunity.status as keyof typeof statusColors] || 'badge-info'}`}>
            {opportunity.status}
          </span>
        </div>
      </div>

      <div className="grid grid-cols-3 gap-4 mb-4">
        <div className="text-center p-3 rounded-lg bg-green-50 dark:bg-green-900/20">
          <p className="text-2xl font-bold text-green-600 dark:text-green-400">+{edge.toFixed(1)}%</p>
          <p className="text-xs text-gray-500 dark:text-gray-400">Edge</p>
        </div>
        <div className="text-center p-3 rounded-lg bg-blue-50 dark:bg-blue-900/20">
          <p className="text-2xl font-bold text-blue-600 dark:text-blue-400">{probability.toFixed(1)}%</p>
          <p className="text-xs text-gray-500 dark:text-gray-400">Model Prob</p>
        </div>
        <div className="text-center p-3 rounded-lg bg-gray-50 dark:bg-gray-700">
          <p className="text-2xl font-bold text-gray-600 dark:text-gray-400">{marketProb.toFixed(1)}%</p>
          <p className="text-xs text-gray-500 dark:text-gray-400">Market Prob</p>
        </div>
      </div>

      <div className="grid grid-cols-3 gap-4 text-sm">
        <div>
          <p className="text-gray-500 dark:text-gray-400">Odds</p>
          <p className="font-mono font-medium">{odds}</p>
        </div>
        <div>
          <p className="text-gray-500 dark:text-gray-400">Market</p>
          <p className="font-medium">{opportunity.market}</p>
        </div>
        <div>
          <p className="text-gray-500 dark:text-gray-400">Bookmaker</p>
          <p className="font-medium">{opportunity.bookmaker}</p>
        </div>
      </div>

      {opportunity.match?.status === 'live' && (
        <div className="mt-4 pt-4 border-t border-gray-200 dark:border-gray-700">
          <p className="text-sm text-gray-500 dark:text-gray-400">
            Match Status: <span className="font-medium text-gray-900 dark:text-white">Live</span>
            {opportunity.match?.current_period && ` • Set ${opportunity.match.current_period}`}
            {opportunity.match?.home_score !== undefined && opportunity.match?.away_score !== undefined && (
              <> • {opportunity.match.home_score} - {opportunity.match.away_score}</>
            )}
          </p>
        </div>
      )}
    </div>
  )
}