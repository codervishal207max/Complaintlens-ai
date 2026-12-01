import { BrowserRouter, Route, Routes } from 'react-router-dom'
import { AuthProvider } from './auth/AuthProvider'
import RequireAuth from './components/auth/RequireAuth'
import { ToastProvider } from './components/common/Toast'
import AppLayout from './components/layout/AppLayout'
import Dashboard from './pages/Dashboard'
import ComplaintPortal from './pages/ComplaintPortal'
import DatasetUpload from './pages/DatasetUpload'
import GrievanceExplorer from './pages/GrievanceExplorer'
import InterventionTracker from './pages/InterventionTracker'
import LoginPage from './pages/LoginPage'
import PreventiveActionCenter from './pages/PreventiveActionCenter'
import RepeatComplaintAnalysis from './pages/RepeatComplaintAnalysis'
import RootCauseIntelligence from './pages/RootCauseIntelligence'
import IntroPage from './pages/IntroPage'

export default function App() {
  return (
    <ToastProvider>
      <BrowserRouter>
        <AuthProvider>
          <Routes>
            <Route path="/login" element={<LoginPage />} />
            <Route element={<RequireAuth />}>
              <Route path="/" element={<IntroPage />} />
              <Route path="/dashboard" element={<AppLayout />}>
                <Route index element={<Dashboard />} />
                <Route path="complaint-portal" element={<ComplaintPortal />} />
                <Route path="grievances" element={<GrievanceExplorer />} />
                <Route path="root-cause" element={<RootCauseIntelligence />} />
                <Route path="repeat" element={<RepeatComplaintAnalysis />} />
                <Route path="actions" element={<PreventiveActionCenter />} />
                <Route path="interventions" element={<InterventionTracker />} />
                <Route path="upload" element={<DatasetUpload />} />
              </Route>
            </Route>
          </Routes>
        </AuthProvider>
      </BrowserRouter>
    </ToastProvider>
  )
}
