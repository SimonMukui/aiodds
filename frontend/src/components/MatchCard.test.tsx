import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MatchCard } from './MatchCard'

const mockMatch = {
  id: '1',
  sport: 'volleyball',
  competition: { name: 'Test League', short_name: 'TL' },
  home_team: { name: 'Home Eagles', short_name: 'HEA' },
  away_team: { name: 'Away Falcons', short_name: 'AFL' },
  status: 'live',
  scheduled_start: new Date().toISOString(),
  actual_start: new Date().toISOString(),
  current_period: 2,
  home_score: 45,
  away_score: 42,
  home_sets_won: 1,
  away_sets_won: 0,
}

describe('MatchCard', () => {
  it('renders match information correctly', () => {
    render(<MatchCard match={mockMatch} />)
    expect(screen.getByText(/Home Eagles/)).toBeInTheDocument()
    expect(screen.getByText(/Away Falcons/)).toBeInTheDocument()
    expect(screen.getByText('Test League')).toBeInTheDocument()
  })

  it('shows live indicator for live matches', () => {
    render(<MatchCard match={mockMatch} />)
    expect(screen.getByText('LIVE')).toBeInTheDocument()
  })

  it('does not show live indicator for scheduled matches', () => {
    render(<MatchCard match={{ ...mockMatch, status: 'scheduled' }} />)
    expect(screen.queryByText('LIVE')).not.toBeInTheDocument()
  })

  it('displays score for live matches', () => {
    render(<MatchCard match={mockMatch} />)
    expect(screen.getByText('45')).toBeInTheDocument()
    expect(screen.getByText('42')).toBeInTheDocument()
  })

  it('displays sets won for volleyball matches', () => {
    render(<MatchCard match={mockMatch} />)
    expect(screen.getByText('1 - 0')).toBeInTheDocument()
  })

  it('shows sport icon', () => {
    render(<MatchCard match={mockMatch} />)
    expect(screen.getByText('🏐')).toBeInTheDocument()
  })

  it('renders without clicking for matches without onClick', () => {
    render(<MatchCard match={mockMatch} />)
    expect(screen.getByTestId('match-card')).toBeInTheDocument()
  })

  it('renders compact variant', () => {
    render(<MatchCard match={mockMatch} compact />)
    expect(screen.getByText(/Home Eagles/)).toBeInTheDocument()
    expect(screen.getByText('🏐')).toBeInTheDocument()
  })

  it('shows time remaining for scheduled matches', () => {
    const futureDate = new Date(Date.now() + 3600000).toISOString()
    // Remove current_period so it shows "Pre-match" instead of "Set 2"
    const { current_period, ...scheduledMatch } = mockMatch
    render(<MatchCard match={{ ...scheduledMatch, status: 'scheduled', scheduled_start: futureDate }} />)
    // Component shows "Pre-match" for scheduled matches in the center column
    expect(screen.getByText('Pre-match')).toBeInTheDocument()
  })
})