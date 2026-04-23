import { Link } from 'react-router-dom'
import { useSplits } from '@/hooks/useSplits'
import { useAuthContext } from '@/context/AuthContext'
import { Card } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { formatMoney } from '@/utils/money'

const statusLabels: Record<string, string> = {
  PENDING: 'Pendiente',
  COMPLETED: 'Completado',
  PARTIAL: 'Parcial',
  CANCELLED: 'Cancelado',
}

const statusColors: Record<string, string> = {
  PENDING: 'bg-yellow-100 text-yellow-800',
  COMPLETED: 'bg-green-100 text-green-800',
  PARTIAL: 'bg-orange-100 text-orange-800',
  CANCELLED: 'bg-gray-100 text-gray-800',
}

export function SplitsPage() {
  const { data: splits = [], isLoading } = useSplits()
  const { user } = useAuthContext()

  if (isLoading) return <div>Cargando...</div>

  return (
    <div className="flex flex-col gap-4">
      <div className="flex justify-between items-center">
        <h1 className="text-2xl font-bold">Splits</h1>
        <Link to="/splits/new">
          <Button>Nuevo split</Button>
        </Link>
      </div>
      {splits.length === 0 ? (
        <Card>
          <p className="text-gray-500">Aún no tienes splits</p>
        </Card>
      ) : (
        splits.map((split) => {
          const isCreator = split.creator_id === user?.id
          const myParticipation = split.participants.find(
            (p) => p.user_id === user?.id
          )
          return (
            <Link key={split.id} to={`/splits/${split.id}`}>
              <Card className="hover:shadow-md transition-shadow">
                <div className="flex justify-between items-start">
                  <div>
                    <div className="font-medium">
                      {split.description || 'Sin descripción'}
                    </div>
                    <div className="text-sm text-gray-500 mt-1">
                      {isCreator
                        ? `Tú lo creaste · Total ${formatMoney(split.total_amount)}`
                        : `Te deben / debes ${formatMoney(myParticipation?.amount || '0')}`}
                    </div>
                    <div className="text-xs text-gray-400 mt-1">
                      {new Date(split.created_at).toLocaleString('es-CO')}
                    </div>
                  </div>
                  <span
                    className={`text-xs px-2 py-1 rounded-full ${statusColors[split.status]}`}
                  >
                    {statusLabels[split.status]}
                  </span>
                </div>
              </Card>
            </Link>
          )
        })
      )}
    </div>
  )
}