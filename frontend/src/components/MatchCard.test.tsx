import { render, screen } from '@testing-library/react'
import { MatchCard } from './MatchCard'

const mockMatch = {
  id: '1',
  sport: { code: 'volleyball', name: 'Volleyball' },
  competition: { name: 'Test League', short_name: 'TL' },
  homeTeam: { name: 'Home Eagles', short_name: 'HEA' },
  awayTeam: { name: 'Away Falcons', short_name: 'AFL' },
  status: 'live',
  scheduledStart: new Date().toISOString(),
  actualStart: new Date().toISOString(),
  currentPeriod: 2,
  homeScore: 45,
  awayScore: 42,
  homeSetsWon: 1,
  awaySetsWon: 0,
}

describe('MatchCard', () => {
  it('renders match information correctly', () => {
    render(<MatchCard match={mockMatch} />)
    expect(screen.getByText('Home Eagles')).toBeInTheDocument()
    expect(screen.getByText('Away Falcons')).toBeInTheDocument()
    expect(screen.getByText('Test League')).toBeInTheDocument()
  })

  it('shows live indicator for live matches', () => {
    render(<MatchCard match={mockMatch} />)
    expect(screen.getByText('LIVE')).toBeInTheDocument()
  })

  it('shows scheduled status for upcoming matches', () => {
    render(<MatchCard match={{ ...mockMatch, status: 'scheduled' }} />)
    expect(screen.getByText('SCHEDULED')).toBeInTheDocument()
  })

  it('shows finished status for completed matches', () => {
    render(<MatchCard match={{ ...mockMatch, status: 'finished' }} />)
    expect(screen.getByText('FINISHED')).toBeInTheDocument()
  })

  it('displays score for live matches', () => {
    render(<MatchCard match={mockMatch} />)
    expect(screen.getByText('45')).toBeInTheDocument()
    expect(screen.getByText('42')).toBeInTheDocument()
  })

  it('displays sets won for volleyball matches', () => {
    render(<MatchCard match={mockMatch} />)
    expect(screen.getByText('Sets: 1 - 0')).toBeInTheDocument()
  })

  it('shows sport icon', () => {
    render(<MatchCard match={mockMatch} />)
    const sportIcon = screen.getByTestId('sport-icon-volleyball')
    expect(sportIcon).toBeInTheDocument()
  })

  it('calls onClick when clicked', () => {
    const handleClick = vi.fn()
    render(<MatchCard match={mockMatch} onClick={handleClick} />)
    screen.getByTestId('match-card').click()
    expect(handleClick).toHaveBeenCalledWith(mockMatch.id)
  })

  it('renders compact variant', () => {
    render(<MatchCard match={mockMatch} variant="compact" />)
    expect(screen.getByTestId('match-card')).toHaveClass('compact')
  })

  it('shows time remaining for scheduled matches', () => {
    const futureDate = new Date(Date.now() + 3600000).toISOString()
    render(<MatchCard match={{ ...mockMatch, status: 'scheduled', scheduledStart: futureDate }} />)
    expect(screen.getByText(/in/i)).toBeInTheDocument()
  })
})