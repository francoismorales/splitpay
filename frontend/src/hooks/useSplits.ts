import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { splitsApi } from '@/api/splits'
import { accountKeys } from './useAccount'
import { transactionKeys } from './useTransactions'

export const splitKeys = {
  all: ['splits'] as const,
  detail: (id: number) => ['splits', id] as const,
}

export function useSplits() {
  return useQuery({
    queryKey: splitKeys.all,
    queryFn: splitsApi.list,
  })
}

export function useSplit(id: number) {
  return useQuery({
    queryKey: splitKeys.detail(id),
    queryFn: () => splitsApi.get(id),
    enabled: !!id,
  })
}

export function useCreateSplit() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: splitsApi.create,
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: splitKeys.all })
    },
  })
}

export function useRespondSplit() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: splitsApi.respond,
    onSuccess: (split) => {
      qc.invalidateQueries({ queryKey: splitKeys.all })
      qc.invalidateQueries({ queryKey: splitKeys.detail(split.id) })
      qc.invalidateQueries({ queryKey: accountKeys.me })
      qc.invalidateQueries({ queryKey: transactionKeys.all })
      qc.invalidateQueries({ queryKey: ['notifications'] })
    },
  })
}