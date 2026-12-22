interface MatchFilterType {
  status: string
  sport: string
  search: string
  page: number
  limit: number
}

interface MatchFiltersProps {
  filters: MatchFilterType
  onChange: (filters: MatchFilterType) => void
}

export function MatchFilters({ filters, onChange }: MatchFiltersProps) {
  const handleChange = (key: string, value: string | number) => {
    onChange({ ...filters, [key]: value })
  }

  return (
    <div className="card" aria-label="card" data-testid="match-filters-card">
      <div className="flex flex-wrap gap-4">
        <div className="flex-1 min-w-[200px]">
          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
            Search
          </label>
          <input
            type="text"
            value={filters.search}
            onChange={(e) => handleChange('search', e.target.value)}
            placeholder="Team, competition..."
              aria-label="Search"
              className="input"
          />
        </div>

        <div className="min-w-[150px]">
          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
            Sport
          </label>
          <select
            value={filters.sport}
            onChange={(e) => handleChange('sport', e.target.value)}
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
            onChange={(e) => handleChange('status', e.target.value)}
            className="input"
            aria-label="Status"
          >
            <option value="">All Status</option>
            <option value="scheduled">Scheduled</option>
            <option value="live">Live</option>
            <option value="finished">Finished</option>
          </select>
        </div>

        <div className="flex items-end">
          <button
            onClick={() => onChange({ status: '', sport: '', search: '', page: 1, limit: 20 })}
            className="btn-secondary"
          >
            Clear Filters
          </button>
        </div>
      </div>
    </div>
  )
}