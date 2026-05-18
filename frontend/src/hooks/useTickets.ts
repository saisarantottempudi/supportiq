import { useState, useEffect, useCallback } from 'react'
import { api } from '@/lib/api'
import type { Ticket, TicketListResponse, TicketStatus, TicketCategory, TicketPriority } from '@/types'

interface TicketFilters {
  page?: number
  page_size?: number
  status?: TicketStatus | ''
  category?: TicketCategory | ''
  priority?: TicketPriority | ''
  search?: string
}

export function useTickets(filters: TicketFilters = {}) {
  const [data, setData] = useState<TicketListResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const fetchTickets = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const params = Object.fromEntries(
        Object.entries(filters).filter(([, v]) => v !== '' && v !== undefined)
      )
      const { data: res } = await api.get<TicketListResponse>('/tickets', { params })
      setData(res)
    } catch (err: unknown) {
      setError('Failed to load tickets')
    } finally {
      setLoading(false)
    }
  }, [JSON.stringify(filters)])

  useEffect(() => { fetchTickets() }, [fetchTickets])

  return { data, loading, error, refetch: fetchTickets }
}

export function useTicket(id: string) {
  const [ticket, setTicket] = useState<Ticket | null>(null)
  const [loading, setLoading] = useState(true)

  const fetch = useCallback(async () => {
    setLoading(true)
    try {
      const { data } = await api.get<Ticket>(`/tickets/${id}`)
      setTicket(data)
    } finally {
      setLoading(false)
    }
  }, [id])

  useEffect(() => { fetch() }, [fetch])

  return { ticket, loading, refetch: fetch }
}
