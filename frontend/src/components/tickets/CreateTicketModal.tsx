import { useState } from 'react'
import { X } from 'lucide-react'
import { api } from '@/lib/api'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'

interface Props {
  onClose: () => void
  onCreated: () => void
}

export function CreateTicketModal({ onClose, onCreated }: Props) {
  const [form, setForm] = useState({
    subject: '',
    body: '',
    customer_email: '',
    customer_name: '',
  })
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setError('')
    try {
      await api.post('/tickets', form)
      onCreated()
    } catch {
      setError('Failed to create ticket')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50">
      <div className="bg-white rounded-xl shadow-xl w-full max-w-lg mx-4">
        <div className="flex items-center justify-between px-6 py-4 border-b">
          <h2 className="text-lg font-semibold">New Ticket</h2>
          <button onClick={onClose} className="text-muted-foreground hover:text-foreground">
            <X className="h-5 w-5" />
          </button>
        </div>
        <form onSubmit={handleSubmit} className="p-6 space-y-4">
          <div>
            <label className="block text-sm font-medium mb-1.5">Customer Email *</label>
            <Input
              type="email"
              required
              value={form.customer_email}
              onChange={(e) => setForm(f => ({ ...f, customer_email: e.target.value }))}
              placeholder="customer@example.com"
            />
          </div>
          <div>
            <label className="block text-sm font-medium mb-1.5">Customer Name</label>
            <Input
              value={form.customer_name}
              onChange={(e) => setForm(f => ({ ...f, customer_name: e.target.value }))}
              placeholder="John Smith"
            />
          </div>
          <div>
            <label className="block text-sm font-medium mb-1.5">Subject *</label>
            <Input
              required
              value={form.subject}
              onChange={(e) => setForm(f => ({ ...f, subject: e.target.value }))}
              placeholder="What is the issue about?"
            />
          </div>
          <div>
            <label className="block text-sm font-medium mb-1.5">Message *</label>
            <textarea
              required
              className="flex min-h-[120px] w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
              value={form.body}
              onChange={(e) => setForm(f => ({ ...f, body: e.target.value }))}
              placeholder="Describe the issue in detail…"
            />
          </div>
          {error && <p className="text-sm text-destructive">{error}</p>}
          <div className="flex justify-end gap-3 pt-2">
            <Button type="button" variant="outline" onClick={onClose}>Cancel</Button>
            <Button type="submit" loading={loading}>
              Create Ticket
            </Button>
          </div>
        </form>
      </div>
    </div>
  )
}
