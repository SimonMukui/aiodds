import { render, screen } from '@testing-library/react'
import { OpportunityCard } from './OpportunityCard'

const mockOpportunity = {
  id: '1',
  match: {
    id: '1',
    home_team: { name: 'Home Eagles', short_name: 'HEA' },
    away_team: { name: 'Away Falcons', short_name: 'AFL' },
    sport: 'volleyball',
    competition: { name: 'Test League' },
    status: 'scheduled',
  },
  market: 'match_winner',
  edge: 0.11,
  model_probability: 0.65,
  market_probability: 0.54,
  odds: 1.85,
  bookmaker: 'Test Bookmaker',
  classification: 'value',
  status: 'active',
}

describe('OpportunityCard', () => {
  it('renders opportunity information correctly', () => {
    render(<OpportunityCard opportunity={mockOpportunity} />)
    expect(screen.getByText(/Home Eagles/)).toBeInTheDocument()
    expect(screen.getByText(/Away Falcons/)).toBeInTheDocument()
    expect(screen.getByText('Test League')).toBeInTheDocument()
  })

  it('displays edge percentage', () => {
    render(<OpportunityCard opportunity={mockOpportunity} />)
    expect(screen.getByText('+11.0%')).toBeInTheDocument()
  })

  it('displays model probability', () => {
    render(<OpportunityCard opportunity={mockOpportunity} />)
    expect(screen.getByText('65.0%')).toBeInTheDocument()
  })

  it('displays market odds', () => {
    render(<OpportunityCard opportunity={mockOpportunity} />)
    expect(screen.getByText('1.85')).toBeInTheDocument()
  })

  it('shows value classification badge', () => {
    render(<OpportunityCard opportunity={mockOpportunity} />)
    expect(screen.getByText('value')).toBeInTheDocument()
  })

  it('shows danger classification badge', () => {
    render(<OpportunityCard opportunity={{ ...mockOpportunity, classification: 'danger' }} />)
    expect(screen.getByText('danger')).toBeInTheDocument()
  })

  it('shows sharp_movement classification badge', () => {
    render(<OpportunityCard opportunity={{ ...mockOpportunity, classification: 'sharp_movement' }} />)
    expect(screen.getByText('sharp_movement')).toBeInTheDocument()
  })

  it('shows active status', () => {
    render(<OpportunityCard opportunity={mockOpportunity} />)
    expect(screen.getByText('active')).toBeInTheDocument()
  })

  it('shows expired status', () => {
    render(<OpportunityCard opportunity={{ ...mockOpportunity, status: 'expired' }} />)
    expect(screen.getByText('expired')).toBeInTheDocument()
  })

  it('renders compact variant', () => {
    render(<OpportunityCard opportunity={mockOpportunity} compact />)
    expect(screen.getByText(/Home Eagles/)).toBeInTheDocument()
    expect(screen.getByText(/match_winner/)).toBeInTheDocument()
  })
})