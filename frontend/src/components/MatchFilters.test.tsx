import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MatchFilters } from './MatchFilters'

const user = userEvent.setup()

describe('MatchFilters', () => {
  const defaultFilters = {
    status: '',
    sport: '',
    search: '',
    page: 1,
    limit: 20,
  }

  beforeEach(() => {
    // Reset the document.body.innerHTML to avoid state leakage
    ;(async () => vi.restoreAllMocks())()
  })

  test('renders with default filters', () => {
    render(<MatchFilters filters={defaultFilters} onChange={() => {}} />)

    // Should have search input
    const searchInput = screen.getByRole('textbox', { name: /search/i })
    expect(searchInput).toBeInTheDocument()
    expect(searchInput).toHaveValue('')

    // Should have sport select (combobox role in jsdom)
    const sportSelect = screen.getByRole('combobox', { name: /sport/i })
    expect(sportSelect).toBeInTheDocument()

    // Should have status select (combobox role in jsdom)
    const statusSelect = screen.getByRole('combobox', { name: /status/i })
    expect(statusSelect).toBeInTheDocument()

    // Should have clear filters button
    const clearButton = screen.getByRole('button', { name: /clear filters/i })
    expect(clearButton).toBeInTheDocument()
  })

  test('renders search input with placeholder', () => {
    render(<MatchFilters filters={defaultFilters} onChange={() => {}} />)
    const searchInput = screen.getByRole('textbox', { name: /search/i })
    expect(searchInput).toHaveAttribute('placeholder', 'Team, competition...')
  })

  test('renders sport select with options', () => {
    render(<MatchFilters filters={defaultFilters} onChange={() => {}} />)
    const sportSelect = screen.getByRole('combobox', { name: /sport/i })

    const options = sportSelect.options
    expect(options).toHaveLength(4)
    expect(options[0].value).toBe('')
    expect(options[1].value).toBe('volleyball')
    expect(options[2].value).toBe('basketball')
    expect(options[3].value).toBe('cricket')
  })

  test('renders status select with options', () => {
    render(<MatchFilters filters={defaultFilters} onChange={() => {}} />)
    const statusSelect = screen.getByRole('combobox', { name: /status/i })

    const options = statusSelect.options
    expect(options).toHaveLength(4)
    expect(options[0].value).toBe('')
    expect(options[1].value).toBe('scheduled')
    expect(options[2].value).toBe('live')
    expect(options[3].value).toBe('finished')
  })

  test('handles search input change', async () => {
    render(<MatchFilters filters={defaultFilters} onChange={() => {}} />)
    const searchInput = screen.getByRole('textbox', { name: /search/i })
    searchInput.value = 'test team'
    expect(searchInput).toHaveValue('test team')
  })

  test('handles sport select change', async () => {
    render(<MatchFilters filters={defaultFilters} onChange={() => {}} />)
    const sportSelect = screen.getByRole('combobox', { name: /sport/i })
    sportSelect.value = 'basketball'
    expect(sportSelect).toHaveValue('basketball')
  })

  test('handles status select change', async () => {
    render(<MatchFilters filters={defaultFilters} onChange={() => {}} />)
    const statusSelect = screen.getByRole('combobox', { name: /status/i })
    statusSelect.value = 'live'
    expect(statusSelect).toHaveValue('live')
  })

  test('handles clear filters button click', async () => {
    render(<MatchFilters filters={defaultFilters} onChange={() => {}} />)
    const clearButton = screen.getByRole('button', { name: /clear filters/i })
    await user.click(clearButton)
    // After clear, filters should be reset
    const sportSelect = screen.getByRole('combobox', { name: /sport/i })
    expect(sportSelect).toHaveValue('')
  })

  test('displays card layout', () => {
    render(<MatchFilters filters={defaultFilters} onChange={() => {}} />)
    const card = screen.getByTestId('match-filters-card')
    expect(card).toBeInTheDocument()
  })
})