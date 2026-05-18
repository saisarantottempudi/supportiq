import { useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { ArrowLeft, Bot, CheckCircle2, RefreshCw } from 'lucide-react'
import { useTicket } from '@/hooks/useTickets'
import { api } from '@/lib/api'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { PriorityBadge, StatusBadge, CategoryBadge, SentimentBadge } from '@/components/tickets/TicketBadges'
import { formatDate } from '@/lib/utils'

export function TicketDetailPage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const { ticket, loading, refetch } = useTicket(id!)
  const [resolving, setResolving] = useState(false)
  const [reprocessing, setReprocessing] = useState(false)
  const [notes, setNotes] = useState('')

  const handleResolve = async () => {
    if (!ticket) return
    setResolving(true)
    try {
      await api.post(`/tickets/${ticket.id}/resolve`, { resolution_notes: notes || undefined })
      await refetch()
    } finally {
      setResolving(false)
    }
  }

  const handleReprocess = async () => {
    if (!ticket) return
    setReprocessing(true)
    try {
      await api.post(`/tickets/${ticket.id}/reprocess`)
      await refetch()
    } finally {
      setReprocessing(false)
    }
  }

  if (loading) {
    return <div className="p-8 text-center text-muted-foreground">Loading ticket…</div>
  }

  if (!ticket) {
    return <div className="p-8 text-center text-muted-foreground">Ticket not found</div>
  }

  return (
    <div className="p-8 max-w-4xl">
      <button
        onClick={() => navigate('/tickets')}
        className="flex items-center gap-1.5 text-sm text-muted-foreground hover:text-foreground mb-6"
      >
        <ArrowLeft className="h-4 w-4" /> Back to tickets
      </button>

      <div className="flex items-start justify-between gap-4 mb-6">
        <div>
          <h1 className="text-xl font-bold">{ticket.subject}</h1>
          <p className="text-sm text-muted-foreground mt-1">
            From {ticket.customer_name || ticket.customer_email} · {formatDate(ticket.created_at)}
          </p>
        </div>
        <div className="flex items-center gap-2 shrink-0">
          <Button variant="outline" size="sm" onClick={handleReprocess} loading={reprocessing}>
            <RefreshCw className="h-3.5 w-3.5" /> Re-analyse
          </Button>
          {ticket.status !== 'resolved' && ticket.status !== 'closed' && (
            <Button size="sm" onClick={handleResolve} loading={resolving}>
              <CheckCircle2 className="h-3.5 w-3.5" /> Resolve
            </Button>
          )}
        </div>
      </div>

      <div className="flex flex-wrap gap-2 mb-6">
        <StatusBadge status={ticket.status} />
        <PriorityBadge priority={ticket.priority} />
        <CategoryBadge category={ticket.category} />
        <SentimentBadge sentiment={ticket.sentiment} />
        {ticket.ai_processed && (
          <span className="inline-flex items-center gap-1 text-xs text-blue-600 bg-blue-50 px-2.5 py-0.5 rounded-full font-medium">
            <Bot className="h-3 w-3" /> AI Processed
            {ticket.ai_confidence && ` · ${Math.round(ticket.ai_confidence * 100)}% confident`}
          </span>
        )}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-6">
          <Card>
            <CardHeader><CardTitle>Customer Message</CardTitle></CardHeader>
            <CardContent>
              <p className="text-sm text-foreground leading-relaxed whitespace-pre-wrap">{ticket.body}</p>
            </CardContent>
          </Card>

          {ticket.ai_draft_response && (
            <Card className="border-blue-200 bg-blue-50/30">
              <CardHeader>
                <CardTitle className="flex items-center gap-2 text-blue-800">
                  <Bot className="h-4 w-4" /> AI Draft Response
                </CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-sm leading-relaxed whitespace-pre-wrap text-slate-700">
                  {ticket.ai_draft_response}
                </p>
              </CardContent>
            </Card>
          )}

          {ticket.status !== 'resolved' && ticket.status !== 'closed' && (
            <Card>
              <CardHeader><CardTitle>Resolution Notes</CardTitle></CardHeader>
              <CardContent>
                <textarea
                  className="w-full rounded-md border border-input bg-background px-3 py-2 text-sm min-h-[80px] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
                  placeholder="Add notes when resolving this ticket…"
                  value={notes}
                  onChange={(e) => setNotes(e.target.value)}
                />
              </CardContent>
            </Card>
          )}

          {ticket.resolution_notes && (
            <Card className="border-green-200 bg-green-50/30">
              <CardHeader><CardTitle className="text-green-800">Resolution</CardTitle></CardHeader>
              <CardContent>
                <p className="text-sm">{ticket.resolution_notes}</p>
                {ticket.resolved_at && (
                  <p className="text-xs text-muted-foreground mt-2">Resolved {formatDate(ticket.resolved_at)}</p>
                )}
              </CardContent>
            </Card>
          )}
        </div>

        <div className="space-y-4">
          {ticket.ai_summary && (
            <Card>
              <CardHeader><CardTitle className="text-sm flex items-center gap-1.5"><Bot className="h-3.5 w-3.5 text-blue-500" />AI Summary</CardTitle></CardHeader>
              <CardContent>
                <p className="text-sm text-muted-foreground">{ticket.ai_summary}</p>
              </CardContent>
            </Card>
          )}

          <Card>
            <CardHeader><CardTitle className="text-sm">Details</CardTitle></CardHeader>
            <CardContent className="space-y-3">
              <div>
                <p className="text-xs text-muted-foreground">Customer</p>
                <p className="text-sm font-medium">{ticket.customer_name || '—'}</p>
                <p className="text-xs text-blue-600">{ticket.customer_email}</p>
              </div>
              <div>
                <p className="text-xs text-muted-foreground">Created</p>
                <p className="text-sm">{formatDate(ticket.created_at)}</p>
              </div>
              <div>
                <p className="text-xs text-muted-foreground">Last updated</p>
                <p className="text-sm">{formatDate(ticket.updated_at)}</p>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}
