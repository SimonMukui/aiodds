import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { vi } from 'vitest'
import { Settings } from './Settings'
import * as authStore from '../store/authStore'
import { api } from '../services/api'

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

// Helper to render with providers and mock auth
const renderWithAuth = (authUser: any = { name: 'Test User', email: 'test@example.com' }, settingsData: any = { data: { theme: 'system', notifications: { email: true, push: true, alerts: true, opportunities: true }, defaultSport: 'volleyball', autoRefresh: 30000 } }) => {
  // Mock the auth store
  vi.spyOn(authStore, 'useAuthStore').mockImplementation((selector?: any) => {
    const state = {
      user: authUser,
      updateUser: vi.fn(),
    }
    return typeof selector === 'function' ? selector(state) : state
  })

  // Mock the API settings call
  vi.spyOn(api, 'get').mockImplementation(async (url: string) => {
    if (url === '/settings') {
      return settingsData
    }
    throw new Error(`Unexpected API call: ${url}`)
  })

  return render(
    <QueryClientProvider client={queryClient}>
      <Settings />
    </QueryClientProvider>
  )
}

describe('Settings', () => {
  beforeEach(() => {
    vi.restoreAllMocks()
    queryClient.clear()
  })

  test('renders with default values', () => {
    renderWithAuth()

    // Should have page title
    const title = screen.getByRole('heading', { name: /settings/i })
    expect(title).toBeInTheDocument()
  })

  test('renders profile form fields', () => {
    renderWithAuth({ name: 'John Doe', email: 'john@example.com' })

    // Should have name input with aria-label
    const nameInput = screen.getByRole('textbox', { name: /name/i })
    expect(nameInput).toBeInTheDocument()
    expect(nameInput).toHaveValue('John Doe')

    // Should have email input with aria-label
    const emailInput = screen.getByRole('textbox', { name: /email/i })
    expect(emailInput).toBeInTheDocument()
    expect(emailInput).toHaveValue('john@example.com')
  })

  test('renders appearance settings', () => {
    renderWithAuth()

    // Should have theme select with aria-label
    const themeSelect = screen.getByRole('combobox', { name: /theme/i })
    expect(themeSelect).toBeInTheDocument()

    // Check options using select query instead of toHaveOption
    const options = themeSelect.querySelectorAll('option')
    expect(options.length).toBeGreaterThan(0)

    const optionValues = Array.from(options).map(opt => opt.value)
    expect(optionValues).toContain('system')
    expect(optionValues).toContain('light')
    expect(optionValues).toContain('dark')
  })

  test('renders notification preferences', () => {
    renderWithAuth()

    // Should have email notifications checkbox
    const emailCheckbox = screen.getByRole('checkbox', { name: /email notifications/i })
    expect(emailCheckbox).toBeInTheDocument()

    // Should have push notifications checkbox
    const pushCheckbox = screen.getByRole('checkbox', { name: /push notifications/i })
    expect(pushCheckbox).toBeInTheDocument()
  })

  test('renders auto refresh interval', () => {
    renderWithAuth()

    // Number input has role "spinbutton" in jsdom
    const refreshInput = screen.getByRole('spinbutton', { name: /auto refresh interval/i })
    expect(refreshInput).toBeInTheDocument()
    expect(refreshInput).toHaveValue(30000)
    expect(refreshInput).toHaveAttribute('min', '5000')
    expect(refreshInput).toHaveAttribute('max', '300000')
  })

  test('handles theme change', async () => {
    renderWithAuth()
    const themeSelect = screen.getByRole('combobox', { name: /theme/i })
    await user.selectOptions(themeSelect, 'dark')
    expect(themeSelect).toHaveValue('dark')
  })

  test('handles email notifications toggle', async () => {
    renderWithAuth()
    const emailCheckbox = screen.getByRole('checkbox', { name: /email notifications/i })
    // Checkbox starts checked (true from mock settings)
    expect(emailCheckbox).toBeChecked()
    await user.click(emailCheckbox)
    // After clicking, it should be unchecked
    expect(emailCheckbox).not.toBeChecked()
  })

  test('renders save button', () => {
    renderWithAuth()

    const saveButton = screen.getByRole('button', { name: /save/i })
    expect(saveButton).toBeInTheDocument()
  })

  test('renders default sport select', () => {
    renderWithAuth()

    const sportSelect = screen.getByRole('combobox', { name: /default sport/i })
    expect(sportSelect).toBeInTheDocument()

    const options = sportSelect.querySelectorAll('option')
    const optionValues = Array.from(options).map(opt => opt.value)
    expect(optionValues).toContain('volleyball')
    expect(optionValues).toContain('basketball')
    expect(optionValues).toContain('cricket')
  })
})