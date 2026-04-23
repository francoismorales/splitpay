import { useMutation } from '@tanstack/react-query'
import { authApi } from '@/api/auth'
import { useAuthContext } from '@/context/AuthContext'

export function useLogin() {
  const { login } = useAuthContext()
  return useMutation({
    mutationFn: authApi.login,
    onSuccess: (data) => {
      login(data.access_token, data.refresh_token, data.user)
    },
  })
}

export function useRegister() {
  const { login } = useAuthContext()
  return useMutation({
    mutationFn: authApi.register,
    onSuccess: (data) => {
      login(data.access_token, data.refresh_token, data.user)
    },
  })
}