import { apiClient } from './client'
import type { Notification } from '@/types/notification'

export const notificationsApi = {
  list: async (unreadOnly = false): Promise<Notification[]> => {
    const response = await apiClient.get<Notification[]>('/notifications', {
      params: { unread_only: unreadOnly },
    })
    return response.data
  },

  markRead: async (id: number): Promise<Notification> => {
    const response = await apiClient.post<Notification>(
      `/notifications/${id}/read`
    )
    return response.data
  },
}