import { FirebaseError } from 'firebase/app'
import {
  createUserWithEmailAndPassword,
  GoogleAuthProvider,
  sendEmailVerification,
  sendPasswordResetEmail,
  signInWithEmailAndPassword,
  signInWithPopup,
  signOut,
} from 'firebase/auth'
import { ArrowLeft, ShieldCheck } from 'lucide-react'
import { useEffect, useState, type FormEvent } from 'react'
import { Link, Navigate, useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../auth/AuthProvider'
import { getFirebaseAuth } from '../auth/firebase'
import Button from '../components/common/Button'

type Mode = 'login' | 'signup'
type RedirectState = { from?: { pathname?: string; search?: string; hash?: string } }

function authMessage(error: unknown, mode: Mode) {
  if (!(error instanceof FirebaseError)) return 'We could not complete that request. Please try again.'
  switch (error.code) {
    case 'auth/invalid-credential':
    case 'auth/wrong-password':
    case 'auth/user-not-found':
      return 'Invalid email or password.'
    case 'auth/invalid-email':
      return 'Enter a valid email address.'
    case 'auth/weak-password':
      return 'Choose a stronger password with at least 8 characters.'
    case 'auth/email-already-in-use':
      return 'We could not create the account. If you already have one, try signing in.'
    case 'auth/popup-closed-by-user':
      return 'Google sign-in was cancelled.'
    case 'auth/popup-blocked':
      return 'Your browser blocked the Google sign-in window. Allow pop-ups and try again.'
    case 'auth/account-exists-with-different-credential':
      return 'This email uses another sign-in method. Try signing in with email and password.'
    case 'auth/unauthorized-domain':
      return 'This website is not authorized for Firebase sign-in. Add its domain to Firebase Authorized domains.'
    case 'auth/too-many-requests':
      return 'Too many attempts. Wait a little and try again.'
    case 'auth/network-request-failed':
      return 'Network error. Check your connection and try again.'
    default:
      return mode === 'signup' ? 'Account creation failed. Check your details and try again.' : 'Sign-in failed. Check your details and try again.'
  }
}

export default function LoginPage() {
  const { user, configured, error: providerError } = useAuth()
  const location = useLocation()
  const navigate = useNavigate()
  const [mode, setMode] = useState<Mode>('login')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const from = (location.state as RedirectState | null)?.from
  const returnTo = from ? `${from.pathname ?? '/dashboard'}${from.search ?? ''}${from.hash ?? ''}` : '/dashboard'

  useEffect(() => {
    if (user?.emailVerified) navigate(returnTo, { replace: true })
  }, [user, navigate, returnTo])

  if (user?.emailVerified) return <Navigate to={returnTo} replace />

  const switchMode = (nextMode: Mode) => {
    setMode(nextMode)
    setError('')
    setNotice('')
  }

  const handleEmailSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setError('')
    setNotice('')
    if (mode === 'signup' && password !== confirmPassword) {
      setError('Passwords do not match.')
      return
    }
    setBusy(true)
    try {
      const auth = getFirebaseAuth()
      if (mode === 'signup') {
        const credential = await createUserWithEmailAndPassword(auth, email.trim(), password)
        try {
          await sendEmailVerification(credential.user)
        } catch {
          await signOut(auth)
          setError('Account created, but we could not send the verification email. Try signing in again to request a new link.')
          return
        }
        await signOut(auth)
        setNotice('Account created. Check your inbox and verify your email before signing in.')
        setMode('login')
        setPassword('')
        setConfirmPassword('')
      } else {
        const credential = await signInWithEmailAndPassword(auth, email.trim(), password)
        if (!credential.user.emailVerified) {
          try {
            await sendEmailVerification(credential.user)
            setNotice('Please verify your email. We sent a new verification link.')
          } catch {
            setError('Your email is not verified, and we could not send a new link. Try again shortly.')
          }
          await signOut(auth)
          return
        }
        navigate(returnTo, { replace: true })
      }
    } catch (e) {
      setError(authMessage(e, mode))
    } finally {
      setBusy(false)
    }
  }

  const handleGoogleSignIn = async () => {
    setError('')
    setNotice('')
    setBusy(true)
    try {
      const result = await signInWithPopup(getFirebaseAuth(), new GoogleAuthProvider())
      if (!result.user.emailVerified) {
        await signOut(getFirebaseAuth())
        setError('Use a verified Google email address to continue.')
        return
      }
      navigate(returnTo, { replace: true })
    } catch (e) {
      setError(authMessage(e, mode))
    } finally {
      setBusy(false)
    }
  }

  const handlePasswordReset = async () => {
    setError('')
    setNotice('')
    if (!email.trim()) {
      setError('Enter your email address first.')
      return
    }
    setBusy(true)
    try {
      await sendPasswordResetEmail(getFirebaseAuth(), email.trim())
      setNotice('If an account exists for that email, password reset instructions have been sent.')
    } catch (e) {
      if (e instanceof FirebaseError && ['auth/user-not-found', 'auth/invalid-email'].includes(e.code)) {
        setNotice('If an account exists for that email, password reset instructions have been sent.')
      } else {
        setError('Could not send reset instructions. Check your connection and try again.')
      }
    } finally {
      setBusy(false)
    }
  }

  return (
    <main className="relative flex min-h-screen items-center justify-center overflow-hidden bg-slate-950 px-4 py-10 text-white">
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(circle_at_20%_20%,rgba(55,200,183,.13),transparent_28rem)]" />
      <div className="relative grid w-full max-w-5xl overflow-hidden rounded-3xl border border-slate-800 bg-slate-900/80 shadow-2xl lg:grid-cols-[1fr_.9fr]">
        <section className="hidden flex-col justify-between border-r border-slate-800 p-10 lg:flex">
          <div>
            <Link to="/" className="inline-flex items-center gap-3">
              <span className="grid h-11 w-11 place-items-center rounded-xl border border-teal-400/30 bg-teal-400/10">
                <img src="/logo.svg" alt="" className="h-6 w-6" />
              </span>
              <span className="font-semibold">ComplaintLens <span className="text-teal-300">AI</span></span>
            </Link>
            <div className="mt-20 max-w-md">
              <div className="mb-4 inline-flex items-center gap-2 rounded-full border border-teal-300/20 bg-teal-300/10 px-3 py-1 text-xs text-teal-200">
                <ShieldCheck size={14} /> Responsible grievance analytics
              </div>
              <h1 className="text-4xl font-semibold leading-tight">Turn recurring complaints into clearer action.</h1>
              <p className="mt-4 leading-7 text-slate-400">Sign in to explore patterns, review root-cause hypotheses, and track demo interventions.</p>
            </div>
          </div>
          <p className="text-xs text-slate-500">Shared demo workspace · Use synthetic data only</p>
        </section>

        <section className="p-6 sm:p-9 lg:p-10">
          <Link to="/" className="mb-7 inline-flex items-center gap-2 text-sm text-slate-400 hover:text-white">
            <ArrowLeft size={16} /> Back to introduction
          </Link>
          <div className="mb-6 lg:hidden">
            <p className="font-semibold">ComplaintLens <span className="text-teal-300">AI</span></p>
            <p className="mt-1 text-sm text-slate-400">Responsible grievance analytics</p>
          </div>
          <h2 className="text-2xl font-semibold">{mode === 'login' ? 'Welcome back' : 'Create your account'}</h2>
          <p className="mt-1 text-sm text-slate-400">{mode === 'login' ? 'Sign in to continue to the dashboard.' : 'Use your email to create a ComplaintLens account.'}</p>

          <div className="mt-6 grid grid-cols-2 rounded-xl bg-slate-800 p-1" role="tablist" aria-label="Account options">
            <button type="button" role="tab" aria-selected={mode === 'login'} onClick={() => switchMode('login')}
              className={`rounded-lg px-3 py-2 text-sm font-medium ${mode === 'login' ? 'bg-slate-700 text-white shadow' : 'text-slate-400 hover:text-white'}`}>Log in</button>
            <button type="button" role="tab" aria-selected={mode === 'signup'} onClick={() => switchMode('signup')}
              className={`rounded-lg px-3 py-2 text-sm font-medium ${mode === 'signup' ? 'bg-slate-700 text-white shadow' : 'text-slate-400 hover:text-white'}`}>Create account</button>
          </div>

          {!configured && (
            <div role="alert" className="mt-5 rounded-xl border border-amber-500/30 bg-amber-500/10 p-3 text-sm text-amber-100">
              Firebase sign-in is not configured. Add the required `VITE_FIREBASE_*` settings to the frontend deployment.
            </div>
          )}
          {providerError && <p role="alert" className="mt-5 rounded-xl border border-red-500/30 bg-red-500/10 p-3 text-sm text-red-200">{providerError}</p>}
          {error && <p role="alert" className="mt-5 rounded-xl border border-red-500/30 bg-red-500/10 p-3 text-sm text-red-200">{error}</p>}
          {notice && <p role="status" className="mt-5 rounded-xl border border-teal-500/30 bg-teal-500/10 p-3 text-sm text-teal-100">{notice}</p>}

          <form onSubmit={(event) => { void handleEmailSubmit(event) }} className="mt-5 space-y-4">
            <div>
              <label htmlFor="login-email" className="mb-1.5 block text-sm font-medium text-slate-300">Email address</label>
              <input id="login-email" type="email" autoComplete="email" required value={email} onChange={(event) => setEmail(event.target.value)}
                className="w-full rounded-xl border border-slate-700 bg-slate-950/70 px-3.5 py-3 text-sm text-white outline-none placeholder:text-slate-600 focus:border-teal-400 focus:ring-2 focus:ring-teal-400/20"
                placeholder="you@example.com" />
            </div>
            <div>
              <label htmlFor="login-password" className="mb-1.5 block text-sm font-medium text-slate-300">Password</label>
              <input id="login-password" type="password" autoComplete={mode === 'login' ? 'current-password' : 'new-password'} minLength={8} required value={password}
                onChange={(event) => setPassword(event.target.value)}
                className="w-full rounded-xl border border-slate-700 bg-slate-950/70 px-3.5 py-3 text-sm text-white outline-none placeholder:text-slate-600 focus:border-teal-400 focus:ring-2 focus:ring-teal-400/20"
                placeholder={mode === 'login' ? 'Your password' : 'At least 8 characters'} />
            </div>
            {mode === 'signup' && (
              <div>
                <label htmlFor="login-confirm-password" className="mb-1.5 block text-sm font-medium text-slate-300">Confirm password</label>
                <input id="login-confirm-password" type="password" autoComplete="new-password" minLength={8} required value={confirmPassword}
                  onChange={(event) => setConfirmPassword(event.target.value)}
                  className="w-full rounded-xl border border-slate-700 bg-slate-950/70 px-3.5 py-3 text-sm text-white outline-none placeholder:text-slate-600 focus:border-teal-400 focus:ring-2 focus:ring-teal-400/20"
                  placeholder="Re-enter your password" />
              </div>
            )}
            {mode === 'login' && <button type="button" disabled={busy || !configured} onClick={() => { void handlePasswordReset() }} className="text-xs font-medium text-teal-300 hover:text-teal-200 disabled:opacity-50">Forgot password?</button>}
            <Button type="submit" disabled={busy || !configured} className="w-full py-3">
              {busy ? 'Please wait...' : mode === 'login' ? 'Log in with email' : 'Create account'}
            </Button>
          </form>

          <div className="my-5 flex items-center gap-3 text-xs text-slate-500"><span className="h-px flex-1 bg-slate-800" />or continue with<span className="h-px flex-1 bg-slate-800" /></div>
          <button type="button" disabled={busy || !configured} onClick={() => { void handleGoogleSignIn() }}
            className="flex w-full items-center justify-center gap-3 rounded-xl border border-slate-700 bg-white px-4 py-3 text-sm font-semibold text-slate-800 transition hover:bg-slate-100 disabled:cursor-not-allowed disabled:opacity-50">
            <span className="font-bold text-blue-600">G</span> Continue with Google
          </button>
          <p className="mt-5 text-center text-xs leading-5 text-slate-500">
            Email accounts must be verified. All signed-in users share the same demo workspace; do not enter real complaint or personal data.
          </p>
        </section>
      </div>
    </main>
  )
}
