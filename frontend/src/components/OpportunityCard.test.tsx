import { render, screen } from '@testing-library/react'
import { OpportunityCard } from './OpportunityCard'

const mockOpportunity = {
  id: '1',
  match: {
    id: '1',
    homeTeam: { name: 'Home Eagles', short_name: 'HEA' },
    awayTeam: { name: 'Away Falcons', short_name: 'AFL' },
    sport: { code: 'volleyball', name: 'Volleyball' },
    competition: { name: 'Test League' },
  },
  marketType: 'match_winner',
  selection: 'home',
  modelProbability: 0.65,
  marketOdds: 1.85,
  impliedProbability: 0.54,
  edge: 0.11,
  kellyFraction: 0.08,
  classification: 'VALUE',
  status: 'ACTIVE',
  confidence: 0.75,
  stakesSuggested: 100,
  maxStake: 500,
  detectedAt: new Date().toISOString(),
  expiresAt: new Date(Date.now() + 1800000).toISOString(),
}

describe('OpportunityCard', () => {
  it('renders opportunity information correctly', () => {
    render(<OpportunityCard opportunity={mockOpportunity} />)
    expect(screen.getByText('Home Eagles vs Away Falcons')).toBeInTheDocument()
    expect(screen.getByText('Match Winner')).toBeInTheDocument()
    expect(screen.getByText('Home')).toBeInTheDocument()
  })

  it('displays edge percentage', () => {
    render(<OpportunityCard opportunity={mockOpportunity} />)
    expect(screen.getByText('11.0%')).toBeInTheDocument()
  })

  it('displays model probability', () => {
    render(<OpportunityCard opportunity={mockOpportunity} />)
    expect(screen.getByText('65.0%')).toBeInTheDocument()
  })

  it('displays market odds', () => {
    render(<OpportunityCard opportunity={mockOpportunity} />)
    expect(screen.getByText('1.85')).toBeInTheDocument()
  })

  it('shows VALUE classification badge', () => {
    render(<OpportunityCard opportunity={mockOpportunity} />)
    expect(screen.getByText('VALUE')).toBeInTheDocument()
  })

  it('shows DANGER classification badge', () => {
    render(<OpportunityCard opportunity={{ ...mockOpportunity, classification: 'DANGER' }} />)
    expect(screen.getByText('DANGER')).toBeInTheDocument()
  })

  it('shows SHARP_MOVEMENT classification badge', () => {
    render(<OpportunityCard opportunity={{ ...mockOpportunity, classification: 'SHARP_MOVEMENT' }} />)
    expect(screen.getByText('SHARP MOVEMENT')).toBeInTheDocument()
  })

  it('shows ACTIVE status', () => {
    render(<OpportunityCard opportunity={mockOpportunity} />)
    expect(screen.getByText('ACTIVE')).toBeInTheDocument()
  })

  it('shows EXPIRED status', () => {
    render(<OpportunityCard opportunity={{ ...mockOpportunity, status: 'EXPIRED' }} />)
    expect(screen.getByText('EXPIRED')).toBeInTheDocument()
  })

  it('displays Kelly fraction', () => {
    render(<OpportunityCard opportunity={mockOpportunity} />)
    expect(screen.getByText('Kelly: 8.0%')).toBeInTheDocument()
  })

  it('displays confidence', () => {
    render(<OpportunityCard opportunity={mockOpportunity} />)
    expect(screen.getByText('Confidence: 75%')).toBeInTheDocument()
  })

  it('displays suggested stake', () => {
    render(<OpportunityCard opportunity={mockOpportunity} />)
    expect(screen.getByText('$100')).toBeInTheDocument()
  })

  it('shows time remaining', () => {
    render(<OpportunityCard opportunity={mockOpportunity} />)
    expect(screen.getByText(/expires in/i)).toBeInTheDocument()
  })

  it('calls onClick when clicked', () => {
    const handleClick = vi.fn()
    render(<OpportunityCard opportunity={mockOpportunity} onClick={handleClick} />)
    screen.getByTestId('opportunity-card').click()
    expect(handleClick).toHaveBeenCalledWith(mockOpportunity.id)
  })

  it('renders compact variant', () => {
    render(<OpportunityCard opportunity={mockOpportunity} variant="compact" />)
    expect(screen.getByTestId('opportunity-card')).toHaveClass('compact')
  })
})