import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { api } from '../services/api'
import { useAuthStore } from '../store/authStore'

export function Settings() {
  const queryClient = useQueryClient()
  const { user, updateUser } = useAuthStore()

  const { data: settings } = useQuery({
    queryKey: ['settings'],
    queryFn: () => api.get('/settings'),
  })

  const updateMutation = useMutation({
    mutationFn: (data: any) => api.put('/settings', data),
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: ['settings'] })
      if (data.user) {
        updateUser(data.user)
      }
    },
  })

  const [formData, setFormData] = useState({
    theme: settings?.data?.theme || 'system',
    notifications: {
      email: settings?.data?.notifications?.email ?? true,
      push: settings?.data?.notifications?.push ?? true,
      alerts: settings?.data?.notifications?.alerts ?? true,
      opportunities: settings?.data?.notifications?.opportunities ?? true,
    },
    defaultSport: settings?.data?.defaultSport || 'volleyball',
    autoRefresh: settings?.data?.autoRefresh ?? 30000,
  })

  const handleChange = (key: string, value: any) => {
    setFormData((prev) => ({ ...prev, [key]: value }))
  }

  const handleNestedChange = (parent: string, key: string, value: any) => {
    setFormData((prev) => ({
      ...prev,
      [parent]: { ...prev[parent], [key]: value },
    }))
  }

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    updateMutation.mutate(formData)
  }

  return (
    <div className="space-y-6 max-w-3xl">
      <div>
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Settings</h1>
        <p className="text-gray-500 dark:text-gray-400 mt-1">
          Configure your preferences and account settings
        </p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Profile Section */}
        <div className="card">
          <h2 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">Profile</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                Name
              </label>
              <input
                type="text"
                value={user?.name || ''}
                onChange={(e) => handleChange('name', e.target.value)}
                className="input"
                aria-label="Name"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                Email
              </label>
              <input
                type="email"
                value={user?.email || ''}
                onChange={(e) => handleChange('email', e.target.value)}
                className="input"
                aria-label="Email"
              />
            </div>
          </div>
        </div>

        {/* Appearance Section */}
        <div className="card">
          <h2 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">Appearance</h2>
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
              Theme
            </label>
            <select
              value={formData.theme}
              onChange={(e) => handleChange('theme', e.target.value)}
              className="input max-w-xs"
              aria-label="Theme"
            >
              <option value="system">System</option>
              <option value="light">Light</option>
              <option value="dark">Dark</option>
            </select>
          </div>
        </div>

        {/* Notifications Section */}
        <div className="card">
          <h2 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">Notifications</h2>
          <div className="space-y-4">
            <label className="flex items-center gap-3">
              <input
                type="checkbox"
                checked={formData.notifications.email}
                onChange={(e) => handleNestedChange('notifications', 'email', e.target.checked)}
                className="h-4 w-4 rounded border-gray-300 text-blue-600 focus:ring-blue-500"
              />
              <span className="text-sm text-gray-700 dark:text-gray-300">Email notifications</span>
            </label>
            <label className="flex items-center gap-3">
              <input
                type="checkbox"
                checked={formData.notifications.push}
                onChange={(e) => handleNestedChange('notifications', 'push', e.target.checked)}
                className="h-4 w-4 rounded border-gray-300 text-blue-600 focus:ring-blue-500"
              />
              <span className="text-sm text-gray-700 dark:text-gray-300">Push notifications</span>
            </label>
            <label className="flex items-center gap-3">
              <input
                type="checkbox"
                checked={formData.notifications.alerts}
                onChange={(e) => handleNestedChange('notifications', 'alerts', e.target.checked)}
                className="h-4 w-4 rounded border-gray-300 text-blue-600 focus:ring-blue-500"
              />
              <span className="text-sm text-gray-700 dark:text-gray-300">Alert notifications</span>
            </label>
            <label className="flex items-center gap-3">
              <input
                type="checkbox"
                checked={formData.notifications.opportunities}
                onChange={(e) => handleNestedChange('notifications', 'opportunities', e.target.checked)}
                className="h-4 w-4 rounded border-gray-300 text-blue-600 focus:ring-blue-500"
              />
              <span className="text-sm text-gray-700 dark:text-gray-300">Opportunity notifications</span>
            </label>
          </div>
        </div>

        {/* Preferences Section */}
        <div className="card">
          <h2 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">Preferences</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                Default Sport
              </label>
              <select
                value={formData.defaultSport}
                onChange={(e) => handleChange('defaultSport', e.target.value)}
                className="input"
                aria-label="Default Sport"
              >
                <option value="volleyball">Volleyball</option>
                <option value="basketball">Basketball</option>
                <option value="cricket">Cricket</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                Auto Refresh Interval (ms)
              </label>
              <input
                type="number"
                value={formData.autoRefresh}
                onChange={(e) => handleChange('autoRefresh', parseInt(e.target.value))}
                className="input"
                min="5000"
                max="300000"
                step="5000"
                aria-label="Auto Refresh Interval"
              />
            </div>
          </div>
        </div>

        {/* Submit */}
        <div className="flex justify-end">
          <button
            type="submit"
            className="btn-primary"
            disabled={updateMutation.isPending}
          >
            {updateMutation.isPending ? 'Saving...' : 'Save Settings'}
          </button>
        </div>
      </form>
    </div>
  )
}