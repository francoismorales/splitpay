import type { User } from './user'
import type { Account } from './account'

export interface AuthResponse {
  access_token: string
  refresh_token: string
  token_type: string
  user: User
  account: Account
}