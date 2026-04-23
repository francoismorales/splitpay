import { Link, Outlet, useNavigate } from 'react-router-dom'
import { useAuthContext } from '@/context/AuthContext'
import { NotificationBell } from './NotificationBell'

export function AppLayout() {
  const { user, logout } = useAuthContext()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white border-b">
        <div className="max-w-5xl mx-auto flex items-center justify-between px-4 py-3">
          <Link to="/" className="text-xl font-bold text-blue-600">
            SplitPay
          </Link>
          <nav className="flex gap-4 items-center">
            <Link to="/" className="text-gray-700 hover:text-blue-600">
              Dashboard
            </Link>
            <Link to="/transfer" className="text-gray-700 hover:text-blue-600">
              Transferir
            </Link>
            <Link to="/splits" className="text-gray-700 hover:text-blue-600">
              Splits
            </Link>
            <NotificationBell />
            <span className="text-sm text-gray-500">{user?.full_name}</span>
            <button
              onClick={handleLogout}
              className="text-sm text-red-600 hover:underline"
            >
              Salir
            </button>
          </nav>
        </div>
      </header>
      <main className="max-w-5xl mx-auto px-4 py-8">
        <Outlet />
      </main>
    </div>
  )
}