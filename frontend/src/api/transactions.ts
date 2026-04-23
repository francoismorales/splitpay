import { apiClient } from './client'
import type {
  Transaction,
  TransactionListResponse,
} from '@/types/transaction'

export const transactionsApi = {
  list: async (params?: {
    page?: number
    page_size?: number
  }): Promise<TransactionListResponse> => {
    const response = await apiClient.get<TransactionListResponse>(
      '/transactions',
      { params }
    )
    return response.data
  },

  transfer: async (data: {
    to_account_number: string
    amount: string
    description?: string
    idempotencyKey?: string
  }): Promise<Transaction> => {
    const response = await apiClient.post<Transaction>(
      '/transactions/transfer',
      {
        to_account_number: data.to_account_number,
        amount: data.amount,
        description: data.description,
      },
      {
        headers: data.idempotencyKey
          ? { 'Idempotency-Key': data.idempotencyKey }
          : undefined,
      }
    )
    return response.data
  },
}