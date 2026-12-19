import { render, screen } from '@testing-library/react'
import { StatCard } from './StatCard'

describe('StatCard', () => {
  const defaultProps = {
    title: 'Test Stat',
    value: '100',
    icon: 'Trophy',
  }

  it('renders correctly with required props', () => {
    render(<StatCard {...defaultProps} />)
    expect(screen.getByText('Test Stat')).toBeInTheDocument()
    expect(screen.getByText('100')).toBeInTheDocument()
  })

  it('renders trend when provided', () => {
    render(<StatCard {...defaultProps} trend="+5%" trendUp={true} />)
    expect(screen.getByText('+5%')).toBeInTheDocument()
  })

  it('renders negative trend correctly', () => {
    render(<StatCard {...defaultProps} trend="-3%" trendUp={false} />)
    expect(screen.getByText('-3%')).toBeInTheDocument()
  })
})