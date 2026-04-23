import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import Decimal from 'decimal.js'
import { useCreateSplit } from '@/hooks/useSplits'
import { Card } from '@/components/ui/Card'
import { Input } from '@/components/ui/Input'
import { Button } from '@/components/ui/Button'
import { formatMoney, isValidAmount } from '@/utils/money'
import { extractErrorMessage } from '@/api/client'

export function CreateSplitPage() {
  const navigate = useNavigate()
  const createSplit = useCreateSplit()

  const [totalAmount, setTotalAmount] = useState('')
  const [description, setDescription] = useState('')
  const [accounts, setAccounts] = useState<string[]>([''])
  const [formError, setFormError] = useState('')

  const addParticipant = () => setAccounts((a) => [...a, ''])
  const removeParticipant = (i: number) =>
    setAccounts((a) => a.filter((_, idx) => idx !== i))
  const updateParticipant = (i: number, val: string) =>
    setAccounts((a) => a.map((v, idx) => (idx === i ? val : v)))

  const nonEmptyAccounts = accounts.filter((a) => a.trim() !== '')

  // Preview de cómo se va a dividir
  const preview =
    isValidAmount(totalAmount) && nonEmptyAccounts.length > 0
      ? (() => {
          const total = new Decimal(totalAmount)
          const n = nonEmptyAccounts.length
          const base = total.dividedBy(n).toDecimalPlaces(2)
          const last = total.minus(base.times(n - 1))
          return { base: base.toString(), last: last.toString(), n }
        })()
      : null

  const handleSubmit = () => {
    setFormError('')
    if (!isValidAmount(totalAmount)) {
      setFormError('Monto total inválido')
      return
    }
    if (nonEmptyAccounts.length === 0) {
      setFormError('Agrega al menos un participante')
      return
    }
    if (new Set(nonEmptyAccounts).size !== nonEmptyAccounts.length) {
      setFormError('Hay números de cuenta duplicados')
      return
    }

    createSplit.mutate(
      {
        total_amount: totalAmount,
        description: description || undefined,
        participant_account_numbers: nonEmptyAccounts,
      },
      {
        onSuccess: (split) => navigate(`/splits/${split.id}`),
      }
    )
  }

  return (
    <Card className="max-w-lg mx-auto">
      <h1 className="text-xl font-bold mb-4">Nuevo split</h1>
      <div className="flex flex-col gap-4">
        <Input
          label="Monto total"
          inputMode="decimal"
          value={totalAmount}
          onChange={(e) => setTotalAmount(e.target.value)}
          placeholder="90000.00"
        />
        <Input
          label="Descripción (opcional)"
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          placeholder="Cena del cumpleaños"
        />
        <div>
          <label className="text-sm font-medium text-gray-700">
            Participantes (números de cuenta)
          </label>
          <div className="flex flex-col gap-2 mt-1">
            {accounts.map((acc, i) => (
              <div key={i} className="flex gap-2">
                <input
                  value={acc}
                  onChange={(e) => updateParticipant(i, e.target.value)}
                  placeholder="1234567890"
                  className="flex-1 px-3 py-2 border border-gray-300 rounded-md"
                />
                {accounts.length > 1 && (
                  <button
                    type="button"
                    onClick={() => removeParticipant(i)}
                    className="px-2 text-red-600"
                  >
                    ✕
                  </button>
                )}
              </div>
            ))}
            <button
              type="button"
              onClick={addParticipant}
              className="text-sm text-blue-600 hover:underline self-start"
            >
              + Agregar participante
            </button>
          </div>
        </div>

        {preview && (
          <div className="bg-blue-50 border border-blue-200 rounded-md p-3 text-sm">
            <div className="font-medium mb-1">Vista previa</div>
            <div>
              Cada uno paga {formatMoney(preview.base)} ({preview.n - 1}{' '}
              participante{preview.n - 1 !== 1 ? 's' : ''})
            </div>
            {preview.base !== preview.last && (
              <div>
                El último paga {formatMoney(preview.last)} (asume el redondeo)
              </div>
            )}
          </div>
        )}

        {formError && <div className="text-sm text-red-600">{formError}</div>}
        {createSplit.isError && (
          <div className="text-sm text-red-600">
            {extractErrorMessage(createSplit.error)}
          </div>
        )}

        <Button onClick={handleSubmit} loading={createSplit.isPending}>
          Crear split
        </Button>
      </div>
    </Card>
  )
}