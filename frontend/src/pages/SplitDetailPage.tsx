import { useParams } from 'react-router-dom'
import { useSplit, useRespondSplit } from '@/hooks/useSplits'
import { useAuthContext } from '@/context/AuthContext'
import { Card } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { formatMoney } from '@/utils/money'
import { extractErrorMessage } from '@/api/client'

export function SplitDetailPage() {
  const { id } = useParams()
  const splitId = Number(id)
  const { data: split, isLoading } = useSplit(splitId)
  const { user } = useAuthContext()
  const respond = useRespondSplit()

  if (isLoading) return <div>Cargando...</div>
  if (!split) return <div>Split no encontrado</div>

  const myParticipation = split.participants.find(
    (p) => p.user_id === user?.id
  )
  const isCreator = split.creator_id === user?.id
  const canRespond =
    myParticipation && myParticipation.status === 'PENDING'

  const handleRespond = (accept: boolean) => {
    respond.mutate({ split_id: splitId, accept })
  }

  return (
    <div className="flex flex-col gap-4 max-w-2xl mx-auto">
      <Card>
        <h1 className="text-2xl font-bold mb-2">
          {split.description || 'Split sin descripción'}
        </h1>
        <div className="text-sm text-gray-500">
          Total: {formatMoney(split.total_amount)} · Estado:{' '}
          <span className="font-medium">{split.status}</span>
        </div>
        {isCreator && (
          <div className="text-sm text-gray-600 mt-2">Tú creaste este split</div>
        )}
      </Card>

      {canRespond && myParticipation && (
        <Card className="border-blue-300 border-2">
          <div className="mb-3">
            Se te pidió pagar{' '}
            <span className="font-semibold">
              {formatMoney(myParticipation.amount)}
            </span>
          </div>
          {respond.isError && (
            <div className="text-sm text-red-600 mb-2">
              {extractErrorMessage(respond.error)}
            </div>
          )}
          <div className="flex gap-2">
            <Button
              onClick={() => handleRespond(true)}
              loading={respond.isPending}
            >
              Aceptar y pagar
            </Button>
            <Button
              variant="secondary"
              onClick={() => handleRespond(false)}
              disabled={respond.isPending}
            >
              Rechazar
            </Button>
          </div>
        </Card>
      )}

      <Card>
        <h2 className="text-lg font-semibold mb-3">Participantes</h2>
        <div className="flex flex-col divide-y">
          {split.participants.map((p) => (
            <div key={p.id} className="py-2 flex justify-between items-center">
              <div>
                <div className="text-sm">Usuario #{p.user_id}</div>
                <div className="text-xs text-gray-500">
                  {formatMoney(p.amount)}
                </div>
              </div>
              <span
                className={`text-xs px-2 py-1 rounded-full ${
                  p.status === 'ACCEPTED'
                    ? 'bg-green-100 text-green-800'
                    : p.status === 'REJECTED'
                      ? 'bg-red-100 text-red-800'
                      : 'bg-yellow-100 text-yellow-800'
                }`}
              >
                {p.status}
              </span>
            </div>
          ))}
        </div>
      </Card>
    </div>
  )
}