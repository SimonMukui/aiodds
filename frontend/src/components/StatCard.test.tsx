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
    render(<StatCard {...defaultProps} trend={{ value: 5, isPositive: true }} />)
    expect(screen.getByText('+5%')).toBeInTheDocument()
  })

  it('renders negative trend correctly', () => {
    render(<StatCard {...defaultProps} trend={{ value: -3, isPositive: false }} />)
    expect(screen.getByText('-3%')).toBeInTheDocument()
  })

  it('applies custom className', () => {
    const { container } = render(<StatCard {...defaultProps} className="custom-class" />)
    expect(container.firstChild).toHaveClass('custom-class')
  })

  it('shows loading state', () => {
    render(<StatCard {...defaultProps} isLoading />)
    expect(screen.getByTestId('stat-card-skeleton')).toBeInTheDocument()
  })

  it('renders subtitle when provided', () => {
    render(<StatCard {...defaultProps} subtitle="vs last week" />)
    expect(screen.getByText('vs last week')).toBeInTheDocument()
  })
})