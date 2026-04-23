import { useState } from 'react'
import { useMyAccount, useDeposit } from '@/hooks/useAccount'
import { useTransactions } from '@/hooks/useTransactions'
import { Card } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { formatMoney, isValidAmount } from '@/utils/money'
import { extractErrorMessage } from '@/api/client'

export function DashboardPage() {
  const { data: account, isLoading } = useMyAccount()
  const { data: txData } = useTransactions(1, 10)
  const deposit = useDeposit()

  const [amount, setAmount] = useState('')
  const [description, setDescription] = useState('')
  const [amountError, setAmountError] = useState('')

  const handleDeposit = () => {
    setAmountError('')
    if (!isValidAmount(amount)) {
      setAmountError('Monto inválido')
      return
    }
    deposit.mutate(
      {
        amount,
        description: description || undefined,
        idempotencyKey: crypto.randomUUID(),
      },
      {
        onSuccess: () => {
          setAmount('')
          setDescription('')
        },
      }
    )
  }

  if (isLoading) return <div>Cargando...</div>
  if (!account) return <div>No se pudo cargar la cuenta</div>

  return (
    <div className="flex flex-col gap-6">
      <Card>
        <div className="flex items-center justify-between">
          <div>
            <div className="text-sm text-gray-500">Saldo</div>
            <div className="text-3xl font-bold">
              {formatMoney(account.balance, account.currency)}
            </div>
          </div>
          <div className="text-right">
            <div className="text-sm text-gray-500">Nº de cuenta</div>
            <div className="font-mono text-lg">{account.account_number}</div>
          </div>
        </div>
      </Card>

      <Card>
        <h2 className="text-lg font-semibold mb-4">Cargar saldo</h2>
        <div className="flex flex-col gap-3">
          <Input
            label="Monto"
            type="text"
            inputMode="decimal"
            value={amount}
            onChange={(e) => setAmount(e.target.value)}
            error={amountError}
            placeholder="50000.00"
          />
          <Input
            label="Descripción (opcional)"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
          />
          {deposit.isError && (
            <div className="text-sm text-red-600">
              {extractErrorMessage(deposit.error)}
            </div>
          )}
          <Button onClick={handleDeposit} loading={deposit.isPending}>
            Cargar
          </Button>
        </div>
      </Card>

      <Card>
        <h2 className="text-lg font-semibold mb-4">Movimientos recientes</h2>
        {!txData || txData.items.length === 0 ? (
          <div className="text-gray-500 text-sm">Sin movimientos</div>
        ) : (
          <div className="flex flex-col divide-y">
            {txData.items.map((tx) => {
              const isIncoming = tx.to_account_id === account.id
              return (
                <div
                  key={tx.id}
                  className="py-3 flex items-center justify-between"
                >
                  <div>
                    <div className="font-medium">
                      {tx.type === 'DEPOSIT' && 'Depósito'}
                      {tx.type === 'TRANSFER' &&
                        (isIncoming ? 'Recibido' : 'Enviado')}
                      {tx.type === 'SPLIT' && 'Split'}
                    </div>
                    <div className="text-xs text-gray-500">
                      {tx.description || '—'}
                    </div>
                    <div className="text-xs text-gray-400">
                      {new Date(tx.created_at).toLocaleString('es-CO')}
                    </div>
                  </div>
                  <div
                    className={`font-semibold ${
                      isIncoming ? 'text-green-600' : 'text-red-600'
                    }`}
                  >
                    {isIncoming ? '+' : '-'}
                    {formatMoney(tx.amount, account.currency)}
                  </div>
                </div>
              )
            })}
          </div>
        )}
      </Card>
    </div>
  )
}