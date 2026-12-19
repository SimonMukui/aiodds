import React from 'react'
import { Routes, Route, useEffect } from 'react-router-dom'
import { Dashboard } from './pages/Dashboard'
import { Matches } from './pages/Matches'
import { MatchDetail } from './pages/MatchDetail'
import { Opportunities } from './pages/Opportunities'
import { Alerts } from './pages/Alerts'
import { Backtesting } from './pages/Backtesting'
import { Settings } from './pages/Settings'
import { Layout } from './components/Layout'
import { useAuthStore } from './store/authStore'

function App() {
  const { initialize } = useAuthStore()

  // Initialize auth on app load
  useEffect(() => {
    initialize()
  }, [initialize])

  return (
    <Layout>
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/matches" element={<Matches />} />
        <Route path="/matches/:matchId" element={<MatchDetail />} />
        <Route path="/opportunities" element={<Opportunities />} />
        <Route path="/alerts" element={<Alerts />} />
        <Route path="/backtesting" element={<Backtesting />} />
        <Route path="/settings" element={<Settings />} />
      </Routes>
    </Layout>
  )
}

export default App
