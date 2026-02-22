import { Routes, Route } from 'react-router-dom'
import Landing from './pages/Landing'
import Dashboard from './pages/Dashboard'
import NewApplication from './pages/NewApplication'
import PreviewGate from './pages/PreviewGate'
import ApplicationDetail from './pages/ApplicationDetail'
import ProfileSetup from './pages/ProfileSetup'
import Settings from './pages/Settings'
import Layout from './components/Layout'

export default function App() {
  return (
    <Routes>
      {/* Public landing page — no app chrome */}
      <Route path="/" element={<Landing />} />

      {/* App routes — with sidebar layout */}
      <Route element={<Layout><Routes><Route path="*" element={null} /></Routes></Layout>}>
        {/* nested below */}
      </Route>
      <Route path="/dashboard" element={<Layout><Dashboard /></Layout>} />
      <Route path="/apply" element={<Layout><NewApplication /></Layout>} />
      <Route path="/preview/:appId" element={<Layout><PreviewGate /></Layout>} />
      <Route path="/applications/:appId" element={<Layout><ApplicationDetail /></Layout>} />
      <Route path="/profile" element={<Layout><ProfileSetup /></Layout>} />
      <Route path="/settings" element={<Layout><Settings /></Layout>} />
    </Routes>
  )
}
