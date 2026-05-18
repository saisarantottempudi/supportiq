export type TicketStatus = 'open' | 'in_progress' | 'resolved' | 'closed'
export type TicketPriority = 'low' | 'medium' | 'high' | 'critical'
export type TicketCategory = 'billing' | 'technical' | 'account' | 'shipping' | 'returns' | 'general'
export type TicketSentiment = 'positive' | 'neutral' | 'negative' | 'frustrated'
export type UserRole = 'agent' | 'supervisor' | 'admin'

export interface Ticket {
  id: string
  subject: string
  body: string
  customer_email: string
  customer_name: string | null
  status: TicketStatus
  priority: TicketPriority | null
  category: TicketCategory | null
  sentiment: TicketSentiment | null
  ai_summary: string | null
  ai_draft_response: string | null
  ai_confidence: number | null
  ai_processed: boolean
  resolution_notes: string | null
  resolved_at: string | null
  assigned_to_id: string | null
  created_at: string
  updated_at: string
}

export interface TicketListResponse {
  items: Ticket[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

export interface User {
  id: string
  email: string
  full_name: string
  role: UserRole
  is_active: boolean
}

export interface TokenResponse {
  access_token: string
  token_type: string
  user: User
}

export interface AnalyticsSummary {
  total_tickets: number
  open_tickets: number
  resolved_tickets: number
  avg_resolution_hours: number | null
  ai_processed_count: number
  by_category: { category: string; count: number }[]
  by_priority: { priority: string; count: number }[]
  by_status: { status: string; count: number }[]
  by_sentiment: { sentiment: string; count: number }[]
  daily_trend: { date: string; count: number }[]
}
