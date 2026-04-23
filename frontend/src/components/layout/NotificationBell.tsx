import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  useNotifications,
  useMarkNotificationRead,
} from '@/hooks/useNotifications'
import type { Notification } from '@/types/notification'

export function NotificationBell() {
  const [open, setOpen] = useState(false)
  const { data: notifications = [] } = useNotifications()
  const markRead = useMarkNotificationRead()
  const navigate = useNavigate()

  const unreadCount = notifications.filter((n) => !n.read).length

  const handleClick = (n: Notification) => {
    if (!n.read) markRead.mutate(n.id)
    if (n.type === 'SPLIT_REQUEST' || n.type === 'SPLIT_COMPLETED') {
      const splitId = n.payload.split_id
      if (typeof splitId === 'number') {
        navigate(`/splits/${splitId}`)
        setOpen(false)
      }
    }
  }

  return (
    <div className="relative">
      <button
        onClick={() => setOpen((v) => !v)}
        className="relative p-2 hover:bg-gray-100 rounded-full"
      >
        🔔
        {unreadCount > 0 && (
          <span className="absolute top-0 right-0 bg-red-600 text-white text-xs rounded-full w-5 h-5 flex items-center justify-center">
            {unreadCount}
          </span>
        )}
      </button>
      {open && (
        <div className="absolute right-0 mt-2 w-80 bg-white border rounded-lg shadow-lg max-h-96 overflow-y-auto z-10">
          {notifications.length === 0 ? (
            <div className="p-4 text-sm text-gray-500">Sin notificaciones</div>
          ) : (
            notifications.map((n) => (
              <button
                key={n.id}
                onClick={() => handleClick(n)}
                className={`w-full text-left p-3 border-b hover:bg-gray-50 ${
                  !n.read ? 'bg-blue-50' : ''
                }`}
              >
                <div className="text-sm font-medium">
                  {n.type === 'SPLIT_REQUEST' && 'Nuevo split pendiente'}
                  {n.type === 'SPLIT_COMPLETED' && 'Split finalizado'}
                  {n.type === 'TRANSFER_RECEIVED' && 'Transferencia recibida'}
                </div>
                <div className="text-xs text-gray-500 mt-1">
                  {new Date(n.created_at).toLocaleString('es-CO')}
                </div>
              </button>
            ))
          )}
        </div>
      )}
    </div>
  )
}