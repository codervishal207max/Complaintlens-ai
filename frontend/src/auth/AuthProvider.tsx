import { onAuthStateChanged, type User } from 'firebase/auth'
import { createContext, useContext, useEffect, useState, type ReactNode } from 'react'
import { getFirebaseAuth, isFirebaseConfigured } from './firebase'

type AuthState = {
  user: User | null
  loading: boolean
  configured: boolean
  error: string | null
}

const AuthContext = createContext<AuthState>({
  user: null,
  loading: true,
  configured: false,
  error: null,
})

export function AuthProvider({ children }: { children: ReactNode }) {
  const configured = isFirebaseConfigured()
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(configured)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!configured) {
      setLoading(false)
      return
    }
    try {
      return onAuthStateChanged(
        getFirebaseAuth(),
        (nextUser) => {
          setUser(nextUser)
          setLoading(false)
          setError(null)
        },
        () => {
          setError('Unable to verify your sign-in. Please refresh and try again.')
          setLoading(false)
        },
      )
    } catch {
      setError('Firebase sign-in is not configured for this deployment.')
      setLoading(false)
    }
  }, [configured])

  return <AuthContext.Provider value={{ user, loading, configured, error }}>{children}</AuthContext.Provider>
}

export function useAuth() {
  return useContext(AuthContext)
}
