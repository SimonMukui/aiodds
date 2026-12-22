import { render, screen } from '@testing-library/react'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { MatchDetail } from './MatchDetail'

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 1000 * 60 * 5,
      retry: 1,
      refetchOnWindowFocus: false,
    },
  },
})

// Mock useParams
vi.mock('react-router-dom', () => ({
  useParams: () => ({
    matchId: 'test-match-123',
  }),
}))

// Create a module-level call counter that resets in beforeEach
let useQueryCallCount = 0

// Mock useQuery globally so components can render without API calls
vi.mock('@tanstack/react-query', async (importOriginal) => {
  const actual = await importOriginal()
  const mockedUseQuery = vi.fn(() => {
    useQueryCallCount++
    if (useQueryCallCount === 1) {
      // First call: match data
      return {
        data: {
          id: 'test-match-123',
          home_team: { name: 'Team A', short_name: 'TA', rating: 1500 },
          away_team: { name: 'Team B', short_name: 'TB', rating: 1450 },
          sport: 'volleyball',
          competition: { name: 'Test Competition' },
          status: 'scheduled',
          scheduled_start: '2024-01-15T10:00:00Z',
          venue: 'Test Venue',
          home_score: 0,
          away_score: 0,
        },
        isLoading: false,
        error: null,
      }
    } else if (useQueryCallCount === 2) {
      // Second call: opportunities data
      return {
        data: { data: [{ id: 'opp-1', value: 0.85, roi: 1.5 }] },
        isLoading: false,
        error: null,
      }
    } else {
      // Third call: odds data
      return {
        data: { data: [{ id: 'odd-1', bookmaker: 'Bet365', market: 'Match Winner', odds: 1.95, implied_probability: 0.51, timestamp: '2024-01-15T10:00:00Z' }] },
        isLoading: false,
        error: null,
      }
    }
  })

  return {
    ...actual,
    useQuery: mockedUseQuery,
  }
})

describe('MatchDetail', () => {
  beforeEach(() => {
    vi.restoreAllMocks()
    useQueryCallCount = 0
    queryClient.clear()
  })

  it('renders with default data', () => {
    render(
      <QueryClientProvider client={queryClient}>
        <MatchDetail />
      </QueryClientProvider>,
    )

    // Should have page title (team names) in h1
    const title = screen.getByRole('heading', { level: 1, name: /team a vs team b/i })
    expect(title).toBeInTheDocument()
  })

  it('renders match info sidebar', () => {
    render(
      <QueryClientProvider client={queryClient}>
        <MatchDetail />
      </QueryClientProvider>,
    )

    // Should have team names in sidebar
    const teamNames = screen.getAllByRole('heading', { name: /team/i })
    expect(teamNames.length).toBeGreaterThan(0)
  })

  it('renders odds history table', () => {
    render(
      <QueryClientProvider client={queryClient}>
        <MatchDetail />
      </QueryClientProvider>,
    )

    // Should have table structure
    const table = screen.getByRole('table')
    expect(table).toBeInTheDocument()
  })

  it('renders opportunities section', () => {
    render(
      <QueryClientProvider client={queryClient}>
        <MatchDetail />
      </QueryClientProvider>,
    )

    // Should have opportunities heading
    const opportunitiesHeading = screen.getByRole('heading', { name: /opportunities/i })
    expect(opportunitiesHeading).toBeInTheDocument()
  })

  it('renders odds history section', () => {
    render(
      <QueryClientProvider client={queryClient}>
        <MatchDetail />
      </QueryClientProvider>,
    )

    // Should have odds data section
    const oddsHeading = screen.getByRole('heading', { name: /odds history/i })
    expect(oddsHeading).toBeInTheDocument()
  })

  it('renders sport name', () => {
    render(
      <QueryClientProvider client={queryClient}>
        <MatchDetail />
      </QueryClientProvider>,
    )

    // Should have sport name in match details sidebar (dt element with class starting with text-gray)
    const sportElements = screen.getAllByText(/volleyball/i)
    // Should have at least one volleyball text
    expect(sportElements.length).toBeGreaterThan(0)
  })

  it('renders competition name', () => {
    render(
      <QueryClientProvider client={queryClient}>
        <MatchDetail />
      </QueryClientProvider>,
    )

    // Should have competition name (appears in header and MatchCard)
    const competitionElements = screen.getAllByText(/test competition/i)
    expect(competitionElements.length).toBeGreaterThan(0)
  })

  it('renders match info card', () => {
    render(
      <QueryClientProvider client={queryClient}>
        <MatchDetail />
      </QueryClientProvider>,
    )

    // Should have Match Info heading in sidebar
    const matchInfoHeading = screen.getByRole('heading', { name: /match info/i })
    expect(matchInfoHeading).toBeInTheDocument()
  })

  it('renders team stats card', () => {
    render(
      <QueryClientProvider client={queryClient}>
        <MatchDetail />
      </QueryClientProvider>,
    )

    // Should have Team Ratings heading
    const teamStatsHeading = screen.getByRole('heading', { name: /team ratings/i })
    expect(teamStatsHeading).toBeInTheDocument()
  })

  it('displays team ratings', () => {
    render(
      <QueryClientProvider client={queryClient}>
        <MatchDetail />
      </QueryClientProvider>,
    )

    // Should have team rating values
    const ratingElements = screen.getAllByText(/rating/i)
    expect(ratingElements.length).toBeGreaterThan(0)
  })
})