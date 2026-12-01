import { Navigate, Outlet, useLocation } from 'react-router-dom'
import Loader from '../common/Loader'
import { useAuth } from '../../auth/AuthProvider'

export default function RequireAuth() {
  const { user, loading } = useAuth()
  const location = useLocation()

  if (loading) return <Loader text="Checking your sign-in..." />
  if (!user?.emailVerified) return <Navigate to="/login" replace state={{ from: location }} />
  return <Outlet />
}
