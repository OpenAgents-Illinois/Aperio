import { Routes, Route } from 'react-router-dom'
import Landing from './pages/Landing'
import WorkspacePage from './pages/WorkspacePage'
import ProfileSetup from './pages/ProfileSetup'
import Settings from './pages/Settings'

export default function App() {
  return (
    <Routes>
      {/* Public landing page */}
      <Route path="/" element={<Landing />} />

      {/* Main workspace — the core app experience */}
      <Route path="/app" element={<WorkspacePage />} />

      {/* Standalone pages (will become modals in future) */}
      <Route path="/profile" element={<ProfileSetup />} />
      <Route path="/settings" element={<Settings />} />
    </Routes>
  )
}
