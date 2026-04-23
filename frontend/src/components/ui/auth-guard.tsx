import { Navigate } from 'react-router-dom'
import { useAuthContext } from '@/context/AuthContext'
import type { ReactNode } from 'react'

export function RequireAuth({ children }: { children: ReactNode }) {
  const { isAuthenticated } = useAuthContext()
  if (!isAuthenticated) return <Navigate to="/login" replace />
  return <>{children}</>
}

export function RedirectIfAuth({ children }: { children: ReactNode }) {
  const { isAuthenticated } = useAuthContext()
  if (isAuthenticated) return <Navigate to="/" replace />
  return <>{children}</>
}