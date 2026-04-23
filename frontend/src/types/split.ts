export type SplitStatus = 'PENDING' | 'COMPLETED' | 'PARTIAL' | 'CANCELLED'
export type SplitParticipantStatus = 'PENDING' | 'ACCEPTED' | 'REJECTED'

export interface SplitParticipant {
  id: number
  user_id: number
  amount: string
  status: SplitParticipantStatus
  responded_at: string | null
  transaction_id: number | null
}

export interface Split {
  id: number
  creator_id: number
  total_amount: string
  description: string | null
  status: SplitStatus
  created_at: string
  participants: SplitParticipant[]
}