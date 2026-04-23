export type TransactionType = 'DEPOSIT' | 'TRANSFER' | 'SPLIT'
export type TransactionStatus = 'PENDING' | 'COMPLETED' | 'FAILED' | 'REVERSED'

export interface Transaction {
  id: number
  from_account_id: number | null
  to_account_id: number | null
  amount: string
  type: TransactionType
  status: TransactionStatus
  reference_id: string
  description: string | null
  created_at: string
}

export interface TransactionListResponse {
  items: Transaction[]
  total: number
  page: number
  page_size: number
}