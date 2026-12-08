
import { useState } from 'react'
import { supabase } from '../lib/supabase'
import { useAuth } from './AuthContext'

type LoginMethod = 'email' | 'phone'
type AuthMode = 'login' | 'register'

export default function AuthScreen() {
  const { refreshProfile } = useAuth()

  const [mode, setMode] = useState<AuthMode>('login')
  const [method, setMethod] = useState<LoginMethod>('email')
  const [fullName, setFullName] = useState('')
  const [identifier, setIdentifier] = useState('')
  const [otp, setOtp] = useState('')
  const [otpSent, setOtpSent] = useState(false)
  const [loading, setLoading] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  const resetMessages = () => {
    setError('')
    setMessage('')
  }

  const changeMode = (nextMode: AuthMode) => {
    setMode(nextMode)
    setOtpSent(false)
    setOtp('')
    setFullName('')
    resetMessages()
  }

  const changeMethod = (nextMethod: LoginMethod) => {
    setMethod(nextMethod)
    setOtpSent(false)
    setOtp('')
    resetMessages()
  }

  const sendOtp = async () => {
    resetMessages()

    const value = identifier.trim()

    if (mode === 'register' && fullName.trim().length < 2) {
      setError('Please enter your full name.')
      return
    }

    if (!value) {
      setError(
        method === 'email'
          ? 'Enter your email address.'
          : 'Enter your phone number with country code, e.g. +91XXXXXXXXXX.',
      )
      return
    }

    setLoading(true)

    try {
      const result =
        method === 'email'
          ? await supabase.auth.signInWithOtp({
              email: value,
              options: {
                shouldCreateUser: mode === 'register',
              },
            })
          : await supabase.auth.signInWithOtp({
              phone: value,
              options: {
                shouldCreateUser: mode === 'register',
              },
            })

      if (result.error) throw result.error

      setOtpSent(true)
      setMessage('OTP sent successfully. Please check your email or phone.')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to send OTP.')
    } finally {
      setLoading(false)
    }
  }

  const verifyOtp = async () => {
    resetMessages()

    if (!otp.trim()) {
      setError('Enter the OTP you received.')
      return
    }

    setLoading(true)

    try {
      const result =
        method === 'email'
          ? await supabase.auth.verifyOtp({
              email: identifier.trim(),
              token: otp.trim(),
              type: 'email',
            })
          : await supabase.auth.verifyOtp({
              phone: identifier.trim(),
              token: otp.trim(),
              type: 'sms',
            })

      if (result.error) throw result.error

      if (mode === 'register') {
        const { data, error: registrationError } = await supabase.rpc(
          'submit_employee_registration',
          {
            p_full_name: fullName.trim(),
          },
        )

        if (registrationError) throw registrationError

        await refreshProfile()

        setMessage(
          `Registration submitted successfully. Your Employee ID is ${data}. Your account is waiting for Admin approval.`,
        )
      } else {
        setMessage('Login successful. Checking your account...')
      }
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : 'OTP verification or registration failed.',
      )
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-[#090d18] flex items-center justify-center p-4 text-slate-100">
      <div className="w-full max-w-md rounded-2xl border border-slate-700 bg-[#111827] p-8 shadow-2xl">
        <div className="mb-8 text-center">
          <h1 className="text-3xl font-bold">GrowthMind AI</h1>
          <p className="mt-2 text-sm text-slate-400">
            {mode === 'login'
              ? 'Sign in to your account'
              : 'Employee Registration'}
          </p>
        </div>

        <div className="mb-6 grid grid-cols-2 gap-2 rounded-lg bg-slate-800 p-1">
          <button
            type="button"
            onClick={() => changeMode('login')}
            disabled={loading}
            className={`rounded-md px-4 py-2 text-sm font-medium ${
              mode === 'login' ? 'bg-blue-600 text-white' : 'text-slate-300'
            }`}
          >
            Login
          </button>

          <button
            type="button"
            onClick={() => changeMode('register')}
            disabled={loading}
            className={`rounded-md px-4 py-2 text-sm font-medium ${
              mode === 'register'
                ? 'bg-blue-600 text-white'
                : 'text-slate-300'
            }`}
          >
            Employee Registration
          </button>
        </div>

        {mode === 'register' && (
          <>
            <label className="mb-2 block text-sm font-medium text-slate-300">
              Full Name
            </label>

            <input
              type="text"
              value={fullName}
              onChange={(event) => setFullName(event.target.value)}
              disabled={otpSent || loading}
              placeholder="Enter your full name"
              className="mb-4 w-full rounded-lg border border-slate-700 bg-slate-900 px-4 py-3 text-white outline-none focus:border-blue-500"
            />
          </>
        )}

        <div className="mb-6 grid grid-cols-2 gap-2 rounded-lg bg-slate-800 p-1">
          <button
            type="button"
            onClick={() => changeMethod('email')}
            disabled={loading || otpSent}
            className={`rounded-md px-4 py-2 text-sm font-medium ${
              method === 'email' ? 'bg-blue-600 text-white' : 'text-slate-300'
            }`}
          >
            Email OTP
          </button>

          <button
            type="button"
            onClick={() => changeMethod('phone')}
            disabled={loading || otpSent}
            className={`rounded-md px-4 py-2 text-sm font-medium ${
              method === 'phone' ? 'bg-blue-600 text-white' : 'text-slate-300'
            }`}
          >
            Mobile OTP
          </button>
        </div>

        <label className="mb-2 block text-sm font-medium text-slate-300">
          {method === 'email' ? 'Email address' : 'Mobile number'}
        </label>

        <input
          type={method === 'email' ? 'email' : 'tel'}
          value={identifier}
          onChange={(event) => setIdentifier(event.target.value)}
          disabled={otpSent || loading}
          placeholder={
            method === 'email' ? 'name@example.com' : '+91XXXXXXXXXX'
          }
          className="mb-4 w-full rounded-lg border border-slate-700 bg-slate-900 px-4 py-3 text-white outline-none focus:border-blue-500"
        />

        {otpSent && (
          <>
            <label className="mb-2 block text-sm font-medium text-slate-300">
              Enter OTP
            </label>

            <input
              type="text"
              inputMode="numeric"
              autoComplete="one-time-code"
              value={otp}
              onChange={(event) => setOtp(event.target.value)}
              placeholder="Enter verification code"
              className="mb-4 w-full rounded-lg border border-slate-700 bg-slate-900 px-4 py-3 text-white outline-none focus:border-blue-500"
            />
          </>
        )}

        {error && (
          <p className="mb-4 rounded-lg bg-red-950/50 p-3 text-sm text-red-300">
            {error}
          </p>
        )}

        {message && (
          <p className="mb-4 rounded-lg bg-green-950/50 p-3 text-sm text-green-300">
            {message}
          </p>
        )}

        {!otpSent ? (
          <button
            type="button"
            onClick={sendOtp}
            disabled={loading}
            className="w-full rounded-lg bg-blue-600 px-4 py-3 font-semibold text-white hover:bg-blue-500 disabled:opacity-50"
          >
            {loading ? 'Sending...' : 'Send OTP'}
          </button>
        ) : (
          <div className="space-y-3">
            <button
              type="button"
              onClick={verifyOtp}
              disabled={loading}
              className="w-full rounded-lg bg-blue-600 px-4 py-3 font-semibold text-white hover:bg-blue-500 disabled:opacity-50"
            >
              {loading
                ? 'Verifying...'
                : mode === 'register'
                  ? 'Verify OTP & Register'
                  : 'Verify OTP & Sign In'}
            </button>

            <button
              type="button"
              onClick={() => {
                setOtpSent(false)
                setOtp('')
                resetMessages()
              }}
              disabled={loading}
              className="w-full text-sm text-slate-400 hover:text-white"
            >
              Change email or mobile number
            </button>
          </div>
        )}

        <p className="mt-6 text-center text-xs text-slate-500">
          Employee registration requires Admin approval. Only authorized
          accounts can access GrowthMind AI.
        </p>
      </div>
    </div>
  )
}
