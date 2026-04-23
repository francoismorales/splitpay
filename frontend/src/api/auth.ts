import { apiClient } from './client'
import type { AuthResponse } from '@/types/auth'

export const authApi = {
  register: async (data: {
    email: string
    password: string
    full_name: string
  }): Promise<AuthResponse> => {
    const response = await apiClient.post<AuthResponse>('/auth/register', data)
    return response.data
  },

  login: async (data: {
    email: string
    password: string
  }): Promise<AuthResponse> => {
    const response = await apiClient.post<AuthResponse>('/auth/login', data)
    return response.data
  },
}