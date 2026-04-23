import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { transactionsApi } from '@/api/transactions'
import { accountKeys } from './useAccount'

export const transactionKeys = {
  all: ['transactions'] as const,
  list: (page: number, pageSize: number) =>
    ['transactions', { page, pageSize }] as const,
}

export function useTransactions(page = 1, pageSize = 20) {
  return useQuery({
    queryKey: transactionKeys.list(page, pageSize),
    queryFn: () => transactionsApi.list({ page, page_size: pageSize }),
  })
}

export function useTransfer() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: transactionsApi.transfer,
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: accountKeys.me })
      qc.invalidateQueries({ queryKey: transactionKeys.all })
    },
  })
}