export type NotificationType =
  | 'SPLIT_REQUEST'
  | 'SPLIT_COMPLETED'
  | 'TRANSFER_RECEIVED'

export interface Notification {
  id: number
  type: NotificationType
  payload: Record<string, unknown>
  read: boolean
  created_at: string
}