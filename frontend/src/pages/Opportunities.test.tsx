import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { Opportunities } from './Opportunities'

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

describe('Opportunities', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  test('renders with default filters', () => {
    const mockFn = vi.fn()
    mockFn.mockResolvedValueOnce({
      data: {
        data: [],
        pagination: {
          page: 1,
          per_page: 20,
          total: 0,
          total_pages: 1,
        },
      },
    })

    render(
      <QueryClientProvider client={queryClient}>
        <Opportunities />
      </QueryClientProvider>
    )

    // Should have page title
    const title = screen.getByRole('heading', { name: /opportunities/i })
    expect(title).toBeInTheDocument()

    // Should have filter components (combobox role due to aria-labels)
    const statusSelect = screen.getByRole('combobox', { name: /status/i })
    expect(statusSelect).toBeInTheDocument()

    const sportSelect = screen.getByRole('combobox', { name: /sport/i })
    expect(sportSelect).toBeInTheDocument()

    const classificationSelect = screen.getByRole('combobox', { name: /classification/i })
    expect(classificationSelect).toBeInTheDocument()
  })
  
  test('renders status filter with options', () => {
    const mockFn = vi.fn()
    mockFn.mockResolvedValueOnce({
      data: {
        data: [],
        pagination: {
          page: 1,
          per_page: 20,
          total: 0,
          total_pages: 1,
        },
      },
    })

    render(
      <QueryClientProvider client={queryClient}>
        <Opportunities />
      </QueryClientProvider>
    )
    const statusSelect = screen.getByRole('combobox', { name: /status/i })

    // Check options exist
    const options = statusSelect.querySelectorAll('option')
    expect(options).toHaveLength(8) // empty + 7 values
    const optionValues = Array.from(options).map(o => o.value)
    expect(optionValues).toContain('active')
    expect(optionValues).toContain('detected')
    expect(optionValues).toContain('strengthening')
    expect(optionValues).toContain('weakening')
    expect(optionValues).toContain('expired')
    expect(optionValues).toContain('invalidated')
    expect(optionValues).toContain('resolved')
    expect(optionValues).toContain('')
  })

  test('renders sport filter with options', () => {
    const mockFn = vi.fn()
    mockFn.mockResolvedValueOnce({
      data: {
        data: [],
        pagination: {
          page: 1,
          per_page: 20,
          total: 0,
          total_pages: 1,
        },
      },
    })

    render(
      <QueryClientProvider client={queryClient}>
        <Opportunities />
      </QueryClientProvider>
    )
    const sportSelect = screen.getByRole('combobox', { name: /sport/i })

    // Check options exist
    const options = sportSelect.querySelectorAll('option')
    expect(options).toHaveLength(5) // empty + 4 values
    const optionValues = Array.from(options).map(o => o.value)
    expect(optionValues).toContain('')
    expect(optionValues).toContain('volleyball')
    expect(optionValues).toContain('basketball')
    expect(optionValues).toContain('cricket')
    expect(optionValues).toContain('soccer')
  })

  test('renders classification filter with options', () => {
    const mockFn = vi.fn()
    mockFn.mockResolvedValueOnce({
      data: {
        data: [],
        pagination: {
          page: 1,
          per_page: 20,
          total: 0,
          total_pages: 1,
        },
      },
    })

    render(
      <QueryClientProvider client={queryClient}>
        <Opportunities />
      </QueryClientProvider>
    )
    const classificationSelect = screen.getByRole('combobox', { name: /classification/i })

    // Check options exist
    const options = classificationSelect.querySelectorAll('option')
    expect(options).toHaveLength(8) // empty + 7 values
    const optionValues = Array.from(options).map(o => o.value)
    expect(optionValues).toContain('')
    expect(optionValues).toContain('value')
    expect(optionValues).toContain('danger')
    expect(optionValues).toContain('sharp_movement')
    expect(optionValues).toContain('wicket_shock')
    expect(optionValues).toContain('set_shock')
    expect(optionValues).toContain('game_shock')
    expect(optionValues).toContain('momentum')
  })

  test('handles status change', async () => {
    const mockFn = vi.fn()
    mockFn.mockResolvedValueOnce({
      data: {
        data: [],
        pagination: {
          page: 1,
          per_page: 20,
          total: 0,
          total_pages: 1,
        },
      },
    })

    render(
      <QueryClientProvider client={queryClient}>
        <Opportunities />
      </QueryClientProvider>
    )
    const statusSelect = screen.getByRole('combobox', { name: /status/i })
    await user.selectOptions(statusSelect, 'detected')
    expect(statusSelect).toHaveValue('detected')
  })

  test('handles sport change', async () => {
    const mockFn = vi.fn()
    mockFn.mockResolvedValueOnce({
      data: {
        data: [],
        pagination: {
          page: 1,
          per_page: 20,
          total: 0,
          total_pages: 1,
        },
      },
    })

    render(
      <QueryClientProvider client={queryClient}>
        <Opportunities />
      </QueryClientProvider>
    )
    const sportSelect = screen.getByRole('combobox', { name: /sport/i })
    await user.selectOptions(sportSelect, 'basketball')
    expect(sportSelect).toHaveValue('basketball')
  })

  test('handles classification change', async () => {
    const mockFn = vi.fn()
    mockFn.mockResolvedValueOnce({
      data: {
        data: [],
        pagination: {
          page: 1,
          per_page: 20,
          total: 0,
          total_pages: 1,
        },
      },
    })

    render(
      <QueryClientProvider client={queryClient}>
        <Opportunities />
      </QueryClientProvider>
    )
    const classificationSelect = screen.getByRole('combobox', { name: /classification/i })
    await user.selectOptions(classificationSelect, 'danger')
    expect(classificationSelect).toHaveValue('danger')
  })

  test('renders card layout', () => {
    const mockFn = vi.fn()
    mockFn.mockResolvedValueOnce({
      data: {
        data: [],
        pagination: {
          page: 1,
          per_page: 20,
          total: 0,
          total_pages: 1,
        },
      },
    })

    render(
      <QueryClientProvider client={queryClient}>
        <Opportunities />
      </QueryClientProvider>
    )
    const card = screen.getByRole('article', { name: /card/i })
    expect(card).toBeInTheDocument()
  })

  test('renders sport filter options', () => {
    const mockFn = vi.fn()
    mockFn.mockResolvedValueOnce({
      data: {
        data: [],
        pagination: {
          page: 1,
          per_page: 20,
          total: 0,
          total_pages: 1,
        },
      },
    })

    render(
      <QueryClientProvider client={queryClient}>
        <Opportunities />
      </QueryClientProvider>
    )
    const sportSelect = screen.getByRole('combobox', { name: /sport/i })
    const options = sportSelect.querySelectorAll('option')
    expect(options).toHaveLength(5) // empty + 4 values
    expect(options[0].value).toBe('')
    expect(options[1].value).toBe('volleyball')
    expect(options[2].value).toBe('basketball')
    expect(options[3].value).toBe('cricket')
    expect(options[4].value).toBe('soccer')
  })
})
