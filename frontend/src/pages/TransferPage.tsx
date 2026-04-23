import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { useNavigate } from 'react-router-dom'
import { useMyAccount } from '@/hooks/useAccount'
import { useTransfer } from '@/hooks/useTransactions'
import { Input } from '@/components/ui/Input'
import { Button } from '@/components/ui/Button'
import { Card } from '@/components/ui/Card'
import { isValidAmount, formatMoney } from '@/utils/money'
import { extractErrorMessage } from '@/api/client'

const schema = z.object({
  to_account_number: z.string().min(10, '10 dígitos'),
  amount: z.string().refine(isValidAmount, 'Monto inválido'),
  description: z.string().optional(),
})

type FormData = z.infer<typeof schema>

export function TransferPage() {
  const navigate = useNavigate()
  const { data: account } = useMyAccount()
  const transfer = useTransfer()
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<FormData>({ resolver: zodResolver(schema) })

  const onSubmit = (data: FormData) => {
    transfer.mutate(
      { ...data, idempotencyKey: crypto.randomUUID() },
      {
        onSuccess: () => navigate('/'),
      }
    )
  }

  return (
    <Card className="max-w-lg mx-auto">
      <h1 className="text-xl font-bold mb-2">Transferir</h1>
      {account && (
        <p className="text-sm text-gray-500 mb-4">
          Saldo disponible:{' '}
          <span className="font-semibold">
            {formatMoney(account.balance, account.currency)}
          </span>
        </p>
      )}
      <form onSubmit={handleSubmit(onSubmit)} className="flex flex-col gap-4">
        <Input
          label="Número de cuenta destino"
          {...register('to_account_number')}
          error={errors.to_account_number?.message}
          placeholder="1234567890"
        />
        <Input
          label="Monto"
          inputMode="decimal"
          {...register('amount')}
          error={errors.amount?.message}
        />
        <Input
          label="Descripción (opcional)"
          {...register('description')}
        />
        {transfer.isError && (
          <div className="text-sm text-red-600">
            {extractErrorMessage(transfer.error)}
          </div>
        )}
        <Button type="submit" loading={transfer.isPending}>
          Enviar
        </Button>
      </form>
    </Card>
  )
}