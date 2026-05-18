import { useNavigate } from 'react-router-dom'
import { timeAgo } from '@/lib/utils'
import { PriorityBadge, StatusBadge, CategoryBadge } from './TicketBadges'
import { Bot } from 'lucide-react'
import type { Ticket } from '@/types'

export function TicketRow({ ticket }: { ticket: Ticket }) {
  const navigate = useNavigate()

  return (
    <tr
      onClick={() => navigate(`/tickets/${ticket.id}`)}
      className="border-b border-border hover:bg-muted/50 cursor-pointer transition-colors"
    >
      <td className="px-4 py-3">
        <div className="flex items-start gap-2">
          {ticket.ai_processed && (
            <span title="AI processed">
              <Bot className="h-3.5 w-3.5 text-blue-500 mt-0.5 shrink-0" aria-label="AI processed" />
            </span>
          )}
          <div>
            <p className="text-sm font-medium text-foreground line-clamp-1">{ticket.subject}</p>
            <p className="text-xs text-muted-foreground mt-0.5 line-clamp-1">{ticket.customer_email}</p>
          </div>
        </div>
      </td>
      <td className="px-4 py-3">
        <StatusBadge status={ticket.status} />
      </td>
      <td className="px-4 py-3">
        <PriorityBadge priority={ticket.priority} />
      </td>
      <td className="px-4 py-3">
        <CategoryBadge category={ticket.category} />
      </td>
      <td className="px-4 py-3 text-xs text-muted-foreground whitespace-nowrap">
        {timeAgo(ticket.created_at)}
      </td>
    </tr>
  )
}
