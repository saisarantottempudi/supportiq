import { useState } from 'react'
import { Search, Plus } from 'lucide-react'
import { useTickets } from '@/hooks/useTickets'
import { TicketRow } from '@/components/tickets/TicketRow'
import { Input } from '@/components/ui/input'
import { Select } from '@/components/ui/select'
import { Button } from '@/components/ui/button'
import { Card } from '@/components/ui/card'
import { CreateTicketModal } from '@/components/tickets/CreateTicketModal'
import type { TicketStatus, TicketPriority, TicketCategory } from '@/types'

export function TicketsPage() {
  const [page, setPage] = useState(1)
  const [search, setSearch] = useState('')
  const [status, setStatus] = useState<TicketStatus | ''>('')
  const [priority, setPriority] = useState<TicketPriority | ''>('')
  const [category, setCategory] = useState<TicketCategory | ''>('')
  const [showCreate, setShowCreate] = useState(false)

  const { data, loading, refetch } = useTickets({ page, page_size: 20, search, status, priority, category })

  return (
    <div className="p-8">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold">Tickets</h1>
          {data && <p className="text-sm text-muted-foreground mt-0.5">{data.total} total</p>}
        </div>
        <Button onClick={() => setShowCreate(true)}>
          <Plus className="h-4 w-4" /> New Ticket
        </Button>
      </div>

      {/* Filters */}
      <div className="flex flex-wrap gap-3 mb-5">
        <div className="relative flex-1 min-w-[200px]">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
          <Input
            placeholder="Search tickets…"
            className="pl-9"
            value={search}
            onChange={(e) => { setSearch(e.target.value); setPage(1) }}
          />
        </div>
        <Select
          className="w-36"
          placeholder="All statuses"
          value={status}
          onChange={(e) => { setStatus(e.target.value as TicketStatus | ''); setPage(1) }}
          options={[
            { value: 'open', label: 'Open' },
            { value: 'in_progress', label: 'In Progress' },
            { value: 'resolved', label: 'Resolved' },
            { value: 'closed', label: 'Closed' },
          ]}
        />
        <Select
          className="w-36"
          placeholder="All priorities"
          value={priority}
          onChange={(e) => { setPriority(e.target.value as TicketPriority | ''); setPage(1) }}
          options={[
            { value: 'critical', label: 'Critical' },
            { value: 'high', label: 'High' },
            { value: 'medium', label: 'Medium' },
            { value: 'low', label: 'Low' },
          ]}
        />
        <Select
          className="w-36"
          placeholder="All categories"
          value={category}
          onChange={(e) => { setCategory(e.target.value as TicketCategory | ''); setPage(1) }}
          options={[
            { value: 'billing', label: '💳 Billing' },
            { value: 'technical', label: '🔧 Technical' },
            { value: 'account', label: '👤 Account' },
            { value: 'shipping', label: '📦 Shipping' },
            { value: 'returns', label: '↩️ Returns' },
            { value: 'general', label: '💬 General' },
          ]}
        />
      </div>

      <Card>
        <div className="overflow-x-auto">
          {loading ? (
            <div className="py-16 text-center text-muted-foreground">Loading tickets…</div>
          ) : data?.items.length === 0 ? (
            <div className="py-16 text-center text-muted-foreground">No tickets found</div>
          ) : (
            <table className="w-full">
              <thead>
                <tr className="border-b bg-muted/30">
                  <th className="px-4 py-3 text-left text-xs font-medium text-muted-foreground uppercase">Ticket</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-muted-foreground uppercase">Status</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-muted-foreground uppercase">Priority</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-muted-foreground uppercase">Category</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-muted-foreground uppercase">Created</th>
                </tr>
              </thead>
              <tbody>
                {data?.items.map((t) => <TicketRow key={t.id} ticket={t} />)}
              </tbody>
            </table>
          )}
        </div>

        {data && data.total_pages > 1 && (
          <div className="flex items-center justify-between px-4 py-3 border-t">
            <p className="text-sm text-muted-foreground">
              Page {data.page} of {data.total_pages}
            </p>
            <div className="flex gap-2">
              <Button variant="outline" size="sm" disabled={page <= 1} onClick={() => setPage(p => p - 1)}>
                Previous
              </Button>
              <Button variant="outline" size="sm" disabled={page >= data.total_pages} onClick={() => setPage(p => p + 1)}>
                Next
              </Button>
            </div>
          </div>
        )}
      </Card>

      {showCreate && (
        <CreateTicketModal
          onClose={() => setShowCreate(false)}
          onCreated={() => { setShowCreate(false); refetch() }}
        />
      )}
    </div>
  )
}
