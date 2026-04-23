import { apiClient } from './client'
import type { Split } from '@/types/split'

export const splitsApi = {
  list: async (): Promise<Split[]> => {
    const response = await apiClient.get<Split[]>('/splits')
    return response.data
  },

  get: async (id: number): Promise<Split> => {
    const response = await apiClient.get<Split>(`/splits/${id}`)
    return response.data
  },

  create: async (data: {
    total_amount: string
    description?: string
    participant_account_numbers: string[]
  }): Promise<Split> => {
    const response = await apiClient.post<Split>('/splits', data)
    return response.data
  },

  respond: async (data: {
    split_id: number
    accept: boolean
  }): Promise<Split> => {
    const response = await apiClient.post<Split>(
      `/splits/${data.split_id}/respond`,
      { accept: data.accept }
    )
    return response.data
  },
}