import { Badge } from '@/components/ui/badge'
import { PRIORITY_COLORS, STATUS_COLORS, SENTIMENT_COLORS, CATEGORY_ICONS } from '@/lib/utils'
import type { TicketPriority, TicketStatus, TicketSentiment, TicketCategory } from '@/types'

export function PriorityBadge({ priority }: { priority: TicketPriority | null }) {
  if (!priority) return null
  return <Badge className={PRIORITY_COLORS[priority]}>{priority}</Badge>
}

export function StatusBadge({ status }: { status: TicketStatus }) {
  return <Badge className={STATUS_COLORS[status]}>{status.replace('_', ' ')}</Badge>
}

export function SentimentBadge({ sentiment }: { sentiment: TicketSentiment | null }) {
  if (!sentiment) return null
  return <Badge className={SENTIMENT_COLORS[sentiment]}>{sentiment}</Badge>
}

export function CategoryBadge({ category }: { category: TicketCategory | null }) {
  if (!category) return null
  return (
    <Badge variant="outline">
      {CATEGORY_ICONS[category]} {category}
    </Badge>
  )
}
