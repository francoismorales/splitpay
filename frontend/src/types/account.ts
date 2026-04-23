export interface Account {
  id: number
  account_number: string
  balance: string // string para preservar precisión decimal
  currency: string
  created_at: string
}