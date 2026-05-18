import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Ticket, AlertCircle, CheckCircle2, Clock, Bot } from 'lucide-react'
import { Card, CardContent } from '@/components/ui/card'
import { api } from '@/lib/api'
import { useTickets } from '@/hooks/useTickets'
import { TicketRow } from '@/components/tickets/TicketRow'
import type { AnalyticsSummary } from '@/types'

function KpiCard({
  icon: Icon,
  label,
  value,
  color,
}: {
  icon: React.ElementType
  label: string
  value: number | string
  color: string
}) {
  return (
    <Card>
      <CardContent className="flex items-center gap-4 p-6">
        <div className={`rounded-xl p-3 ${color}`}>
          <Icon className="h-5 w-5 text-white" />
        </div>
        <div>
          <p className="text-2xl font-bold">{value}</p>
          <p className="text-sm text-muted-foreground">{label}</p>
        </div>
      </CardContent>
    </Card>
  )
}

export function DashboardPage() {
  const [summary, setSummary] = useState<AnalyticsSummary | null>(null)
  const { data, loading } = useTickets({ page: 1, page_size: 8, status: 'open' })
  const navigate = useNavigate()

  useEffect(() => {
    api.get<AnalyticsSummary>('/analytics/summary?days=30').then(({ data }) => setSummary(data))
  }, [])

  return (
    <div className="p-8">
      <div className="mb-8">
        <h1 className="text-2xl font-bold">Dashboard</h1>
        <p className="text-muted-foreground text-sm mt-1">Last 30 days overview</p>
      </div>

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <KpiCard icon={Ticket} label="Total Tickets" value={summary?.total_tickets ?? '—'} color="bg-blue-500" />
        <KpiCard icon={AlertCircle} label="Open" value={summary?.open_tickets ?? '—'} color="bg-orange-500" />
        <KpiCard icon={CheckCircle2} label="Resolved" value={summary?.resolved_tickets ?? '—'} color="bg-green-500" />
        <KpiCard
          icon={Clock}
          label="Avg Resolution"
          value={summary?.avg_resolution_hours ? `${summary.avg_resolution_hours}h` : '—'}
          color="bg-purple-500"
        />
      </div>

      <Card>
        <div className="px-6 py-4 border-b flex items-center justify-between">
          <h2 className="font-semibold">Recent Open Tickets</h2>
          <button
            onClick={() => navigate('/tickets')}
            className="text-sm text-blue-600 hover:underline"
          >
            View all
          </button>
        </div>
        <div className="overflow-x-auto">
          {loading ? (
            <div className="py-12 text-center text-muted-foreground text-sm">Loading…</div>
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
                {data?.items.map((ticket) => (
                  <TicketRow key={ticket.id} ticket={ticket} />
                ))}
              </tbody>
            </table>
          )}
        </div>
      </Card>
    </div>
  )
}
