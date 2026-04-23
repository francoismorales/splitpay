import { apiClient } from './client'
import type { Account } from '@/types/account'
import type { Transaction } from '@/types/transaction'

export const accountsApi = {
  getMe: async (): Promise<Account> => {
    const response = await apiClient.get<Account>('/accounts/me')
    return response.data
  },

  deposit: async (data: {
    amount: string
    description?: string
    idempotencyKey?: string
  }): Promise<Transaction> => {
    const response = await apiClient.post<Transaction>(
      '/accounts/me/deposit',
      { amount: data.amount, description: data.description },
      {
        headers: data.idempotencyKey
          ? { 'Idempotency-Key': data.idempotencyKey }
          : undefined,
      }
    )
    return response.data
  },
}