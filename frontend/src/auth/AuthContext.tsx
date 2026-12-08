
import {
  createContext,
  useContext,
  useEffect,
  useCallback,
  useState,
  type ReactNode,
} from 'react'

import type { Session, User } from '@supabase/supabase-js'
import { supabase } from '../lib/supabase'

export interface UserProfile {
  user_id: string
  full_name: string | null
  email: string | null
  phone: string | null
  role: 'admin' | 'employee'
  approval_status: 'pending' | 'approved' | 'rejected'
}

interface AuthContextValue {
  session: Session | null
  user: User | null
  profile: UserProfile | null
  role: UserProfile['role'] | null
  approvalStatus: UserProfile['approval_status'] | null
  loading: boolean
  profileLoading: boolean
  signOut: () => Promise<void>
  refreshProfile: () => Promise<void>
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [session, setSession] = useState<Session | null>(null)
  const [profile, setProfile] = useState<UserProfile | null>(null)
  const [loading, setLoading] = useState(true)
  const [profileLoading, setProfileLoading] = useState(false)

  const user = session?.user ?? null

  useEffect(() => {
    let mounted = true

    const {
      data: { subscription },
    } = supabase.auth.onAuthStateChange((_event, currentSession) => {
      if (mounted) {
        setSession(currentSession)
        setLoading(false)
      }
    })

    supabase.auth.getSession().then(({ data, error }) => {
      if (!mounted) return

      if (error) {
        console.error('Session check failed:', error.message)
      }

      setSession(data.session)
      setLoading(false)
    })

    return () => {
      mounted = false
      subscription.unsubscribe()
    }
  }, [])

  // Always fetch the currently authenticated user from Supabase.
  // This avoids using an outdated session immediately after OTP verification.
  const refreshProfile = useCallback(async () => {
    setProfileLoading(true)

    try {
      const {
        data: { user: currentUser },
        error: userError,
      } = await supabase.auth.getUser()

      if (userError) throw userError

      if (!currentUser) {
        setProfile(null)
        return
      }

      const { data, error } = await supabase
        .from('profiles')
        .select('user_id, full_name, email, phone, role, approval_status')
        .eq('user_id', currentUser.id)
        .maybeSingle()

      if (error) throw error

      setProfile(data as UserProfile | null)
    } catch (error) {
      console.error('Profile fetch failed:', error)
      setProfile(null)
    } finally {
      setProfileLoading(false)
    }
  }, [])

  useEffect(() => {
    if (loading) return

    if (!user) {
      setProfile(null)
      setProfileLoading(false)
      return
    }

    void refreshProfile()
  }, [loading, user?.id, refreshProfile])

  const signOut = async () => {
    const { error } = await supabase.auth.signOut()

    if (error) {
      throw error
    }

    setSession(null)
    setProfile(null)
  }

  return (
    <AuthContext.Provider
      value={{
        session,
        user,
        profile,
        role: profile?.role ?? null,
        approvalStatus: profile?.approval_status ?? null,
        loading,
        profileLoading,
        signOut,
        refreshProfile,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const context = useContext(AuthContext)

  if (!context) {
    throw new Error('useAuth must be used inside AuthProvider')
  }

  return context
}
