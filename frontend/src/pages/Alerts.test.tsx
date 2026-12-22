import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { Alerts } from './Alerts'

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
      data: { data: [] },
      isLoading: false,
      error: null,
    }),
  }
})

describe('Alerts', () => {
  const defaultFilters = {
    classification: '',
    severity: '',
    acknowledged: '',
    page: 1,
    limit: 20,
  }

  beforeEach(() => {
    ;(async () => vi.restoreAllMocks())()
  })

  test('renders with default filters', () => {
    render(
      <QueryClientProvider client={queryClient}>
        <Alerts />
      </QueryClientProvider>
    )

    // Should have page title
    const title = screen.getByRole('heading', { name: /alerts/i })
    expect(title).toBeInTheDocument()

    // Should have classification filter (combobox role due to aria-label)
    const classificationSelect = screen.getByRole('combobox', { name: /classification/i })
    expect(classificationSelect).toBeInTheDocument()

    // Should have severity filter (combobox role due to aria-label)
    const severitySelect = screen.getByRole('combobox', { name: /severity/i })
    expect(severitySelect).toBeInTheDocument()

    // Should have acknowledged filter (combobox role due to aria-label)
    const acknowledgedSelect = screen.getByRole('combobox', { name: /acknowledged/i })
    expect(acknowledgedSelect).toBeInTheDocument()

    // Should have clear filters button
    const clearButton = screen.getByRole('button', { name: /clear filters/i })
    expect(clearButton).toBeInTheDocument()
  })

  test('renders classification filter with options', () => {
    render(
      <QueryClientProvider client={queryClient}>
        <Alerts />
      </QueryClientProvider>
    )
    const classificationSelect = screen.getByRole('combobox', { name: /classification/i })

    // Check options exist by querying the select element's options
    const options = classificationSelect.querySelectorAll('option')
    expect(options).toHaveLength(7) // empty + 6 values
    const optionValues = Array.from(options).map(o => o.value)
    expect(optionValues).toContain('')
    expect(optionValues).toContain('value')
    expect(optionValues).toContain('danger')
    expect(optionValues).toContain('sharp_movement')
    expect(optionValues).toContain('set_shock')
    expect(optionValues).toContain('game_shock')
  })

  test('renders severity filter with options', () => {
    render(
      <QueryClientProvider client={queryClient}>
        <Alerts />
      </QueryClientProvider>
    )
    const severitySelect = screen.getByRole('combobox', { name: /severity/i })

    // Check options exist
    const options = severitySelect.querySelectorAll('option')
    expect(options).toHaveLength(5) // empty + 4 values
    const optionValues = Array.from(options).map(o => o.value)
    expect(optionValues).toContain('')
    expect(optionValues).toContain('low')
    expect(optionValues).toContain('medium')
    expect(optionValues).toContain('high')
    expect(optionValues).toContain('critical')
  })

  test('renders acknowledged filter with options', () => {
    render(
      <QueryClientProvider client={queryClient}>
        <Alerts />
      </QueryClientProvider>
    )
    const acknowledgedSelect = screen.getByRole('combobox', { name: /acknowledged/i })

    // Check options exist
    const options = acknowledgedSelect.querySelectorAll('option')
    expect(options).toHaveLength(3) // empty + 2 values
    const optionValues = Array.from(options).map(o => o.value)
    expect(optionValues).toContain('')
    expect(optionValues).toContain('true')
    expect(optionValues).toContain('false')
  })

  test('handles classification change', async () => {
    render(
      <QueryClientProvider client={queryClient}>
        <Alerts />
      </QueryClientProvider>
    )
    const classificationSelect = screen.getByRole('combobox', { name: /classification/i })
    await user.selectOptions(classificationSelect, 'danger')
    expect(classificationSelect).toHaveValue('danger')
  })

  test('handles severity change', async () => {
    render(
      <QueryClientProvider client={queryClient}>
        <Alerts />
      </QueryClientProvider>
    )
    const severitySelect = screen.getByRole('combobox', { name: /severity/i })
    await user.selectOptions(severitySelect, 'high')
    expect(severitySelect).toHaveValue('high')
  })

  test('handles acknowledged change', async () => {
    render(
      <QueryClientProvider client={queryClient}>
        <Alerts />
      </QueryClientProvider>
    )
    const acknowledgedSelect = screen.getByRole('combobox', { name: /acknowledged/i })
    await user.selectOptions(acknowledgedSelect, 'true')
    expect(acknowledgedSelect).toHaveValue('true')
  })

  test('renders no alerts message when data is empty', () => {
    // Mock empty data - render with QueryClientProvider
    render(
      <QueryClientProvider client={queryClient}>
        <Alerts />
      </QueryClientProvider>
    )
    // Should show "No alerts found" message when data is empty
    const noAlerts = screen.getByText('No alerts found')
    expect(noAlerts).toBeInTheDocument()
  })
})