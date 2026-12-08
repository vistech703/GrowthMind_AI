
import { useState } from 'react'
import { useAuth } from './AuthContext'
import AuthScreen from './AuthScreen'
import App from '../App'

export default function AuthGate() {
  const {
    user,
    profile,
    loading,
    profileLoading,
    signOut,
  } = useAuth()

  const [signOutError, setSignOutError] = useState('')

  const handleSignOut = async () => {
    try {
      setSignOutError('')
      await signOut()
    } catch (error) {
      setSignOutError(
        error instanceof Error ? error.message : 'Unable to sign out.',
      )
    }
  }

  if (loading) {
    return (
      <StatusScreen message="Checking your login..." />
    )
  }

  if (!user) {
    return <AuthScreen />
  }

  if (profileLoading) {
    return (
      <StatusScreen message="Loading your account..." />
    )
  }

  if (!profile) {
    return (
      <StatusScreen
        title="Profile Not Found"
        message="Your profile could not be found. Please contact the administrator."
        action="Sign Out"
        onAction={handleSignOut}
        error={signOutError}
      />
    )
  }

  if (profile.approval_status === 'pending') {
    return (
      <StatusScreen
        title="Registration Pending"
        message="Your registration request has been submitted. Please wait for Admin approval."
        action="Sign Out"
        onAction={handleSignOut}
        error={signOutError}
      />
    )
  }

  if (profile.approval_status === 'rejected') {
    return (
      <StatusScreen
        title="Access Denied"
        message="Your registration request was rejected. Please contact the administrator."
        action="Sign Out"
        onAction={handleSignOut}
        error={signOutError}
      />
    )
  }

  if (profile.approval_status !== 'approved') {
    return (
      <StatusScreen
        title="Account Status Unavailable"
        message="Your account status could not be verified."
        action="Sign Out"
        onAction={handleSignOut}
        error={signOutError}
      />
    )
  }

  if (profile.role !== 'admin' && profile.role !== 'employee') {
    return (
      <StatusScreen
        title="Access Denied"
        message="Your account does not have a valid role."
        action="Sign Out"
        onAction={handleSignOut}
        error={signOutError}
      />
    )
  }

  // Approved Admin or Employee can access the existing dashboard.
  return <App />
}

function StatusScreen({
  title = 'GrowthMind AI',
  message,
  action,
  onAction,
  error,
}: {
  title?: string
  message: string
  action?: string
  onAction?: () => void
  error?: string
}) {
  return (
    <div className="min-h-screen bg-[#090d18] flex items-center justify-center p-4 text-slate-100">
      <div className="w-full max-w-md rounded-2xl border border-slate-700 bg-[#111827] p-8 text-center shadow-2xl">
        <h1 className="text-2xl font-bold">{title}</h1>

        <p className="mt-4 text-sm text-slate-300">
          {message}
        </p>

        {error && (
          <p className="mt-4 text-sm text-red-300">
            {error}
          </p>
        )}

        {action && onAction && (
          <button
            type="button"
            onClick={onAction}
            className="mt-6 w-full rounded-lg bg-blue-600 px-4 py-3 font-semibold text-white hover:bg-blue-500"
          >
            {action}
          </button>
        )}
      </div>
    </div>
  )
}
