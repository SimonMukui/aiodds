import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { Backtesting } from './Backtesting'

const user = userEvent.setup()

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 1000 * 60 * 5,
      retry: 1,
      refetchOnWindowFocus: false,
    },
  },
})

// Mock useQuery globally so components can render without API calls
vi.mock('@tanstack/react-query', async (importOriginal) => {
  const actual = await importOriginal()
  return {
    ...actual,
    useQuery: () => ({
      data: { data: [], pagination: { page: 1, total_pages: 1, total: 0 } },
      isLoading: false,
      error: null,
    }),
  }
})

describe('Backtesting', () => {
  beforeEach(() => {
    vi.restoreAllMocks()
    queryClient.clear()
  })

  test('renders with default filters', () => {
    render(
      <QueryClientProvider client={queryClient}>
        <Backtesting />
      </QueryClientProvider>,
    )

    // Should have page title
    const title = screen.getByRole('heading', { name: /backtesting/i })
    expect(title).toBeInTheDocument()

    // Should have filter components (combobox role due to aria-labels)
    const sportSelect = screen.getByRole('combobox', { name: /sport/i })
    expect(sportSelect).toBeInTheDocument()

    const statusSelect = screen.getByRole('combobox', { name: /status/i })
    expect(statusSelect).toBeInTheDocument()

    // Should have Run New Backtest button
    const runButton = screen.getByRole('button', { name: /run new backtest/i })
    expect(runButton).toBeInTheDocument()
  })

  test('renders sport filter with options', () => {
    render(
      <QueryClientProvider client={queryClient}>
        <Backtesting />
      </QueryClientProvider>,
    )
    const sportSelect = screen.getByRole('combobox', { name: /sport/i })

    // Check options exist
    const options = sportSelect.querySelectorAll('option')
    expect(options).toHaveLength(4) // empty + 3 sports
    const optionValues = Array.from(options).map(o => o.value)
    expect(optionValues).toContain('')
    expect(optionValues).toContain('volleyball')
    expect(optionValues).toContain('basketball')
    expect(optionValues).toContain('cricket')
  })

  test('renders status filter with options', () => {
    render(
      <QueryClientProvider client={queryClient}>
        <Backtesting />
      </QueryClientProvider>,
    )
    const statusSelect = screen.getByRole('combobox', { name: /status/i })

    // Check options exist
    const options = statusSelect.querySelectorAll('option')
    expect(options).toHaveLength(5) // empty + 4 statuses
    const optionValues = Array.from(options).map(o => o.value)
    expect(optionValues).toContain('')
    expect(optionValues).toContain('pending')
    expect(optionValues).toContain('running')
    expect(optionValues).toContain('completed')
    expect(optionValues).toContain('failed')
  })

  test('handles sport change', async () => {
    render(
      <QueryClientProvider client={queryClient}>
        <Backtesting />
      </QueryClientProvider>,
    )
    const sportSelect = screen.getByRole('combobox', { name: /sport/i })
    await user.selectOptions(sportSelect, 'basketball')
    expect(sportSelect).toHaveValue('basketball')
  })

  test('handles status change', async () => {
    render(
      <QueryClientProvider client={queryClient}>
        <Backtesting />
      </QueryClientProvider>,
    )
    const statusSelect = screen.getByRole('combobox', { name: /status/i })
    await user.selectOptions(statusSelect, 'completed')
    expect(statusSelect).toHaveValue('completed')
  })

  test('has clear filters button', () => {
    render(
      <QueryClientProvider client={queryClient}>
        <Backtesting />
      </QueryClientProvider>,
    )
    const clearButton = screen.getByRole('button', { name: /clear filters/i })
    expect(clearButton).toBeInTheDocument()
  })

  test('opens run dialog when Run New Backtest clicked', async () => {
    render(
      <QueryClientProvider client={queryClient}>
        <Backtesting />
      </QueryClientProvider>,
    )

    const runButton = screen.getByRole('button', { name: /run new backtest/i })
    await user.click(runButton)

    // Should show dialog
    const dialogTitle = screen.getByRole('heading', { name: /run new backtest/i })
    expect(dialogTitle).toBeInTheDocument()
  })

  test('renders run dialog with sport select', async () => {
    render(
      <QueryClientProvider client={queryClient}>
        <Backtesting />
      </QueryClientProvider>,
    )

    const runButton = screen.getByRole('button', { name: /run new backtest/i })
    await user.click(runButton)

    // Should have sport select in dialog (combobox role due to aria-label)
    const sportSelect = screen.getByRole('combobox', { name: /sport for backtest/i })
    expect(sportSelect).toBeInTheDocument()
  })

  test('renders cancel button in run dialog', async () => {
    render(
      <QueryClientProvider client={queryClient}>
        <Backtesting />
      </QueryClientProvider>,
    )

    const runButton = screen.getByRole('button', { name: /run new backtest/i })
    await user.click(runButton)

    // Should have cancel button
    const cancelButton = screen.getByRole('button', { name: /cancel/i })
    expect(cancelButton).toBeInTheDocument()
  })
})