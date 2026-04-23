import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { accountsApi } from '@/api/accounts'

export const accountKeys = {
  me: ['account', 'me'] as const,
}

export function useMyAccount() {
  return useQuery({
    queryKey: accountKeys.me,
    queryFn: accountsApi.getMe,
  })
}

export function useDeposit() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: accountsApi.deposit,
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: accountKeys.me })
      qc.invalidateQueries({ queryKey: ['transactions'] })
    },
  })
}