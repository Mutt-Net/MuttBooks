import { render, screen, fireEvent } from '@testing-library/react'
import { describe, it, expect, vi } from 'vitest'
import { InvoicesView } from '../InvoicesView'
import type { Invoice } from '../../types'

const mockInvoices: Invoice[] = [
  {
    id: 1, client_name: 'ACME Ltd', amount: 500, status: 'sent',
    issue_date: '2026-04-01', due_date: '2026-04-30',
    description: 'Service work', source: null, external_id: null,
  },
  {
    id: 2, client_name: 'Beta Corp', amount: 250, status: 'paid',
    issue_date: '2026-03-15', due_date: '2026-04-15',
    description: null, source: null, external_id: null,
  },
]

describe('InvoicesView', () => {
  it('renders client names', () => {
    render(<InvoicesView invoices={mockInvoices} onStatusChange={vi.fn()} />)
    expect(screen.getByText('ACME Ltd')).toBeInTheDocument()
    expect(screen.getByText('Beta Corp')).toBeInTheDocument()
  })

  it('renders status badges', () => {
    render(<InvoicesView invoices={mockInvoices} onStatusChange={vi.fn()} />)
    expect(screen.getByText('sent')).toBeInTheDocument()
    expect(screen.getByText('paid')).toBeInTheDocument()
  })

  it('renders invoice amounts', () => {
    render(<InvoicesView invoices={mockInvoices} onStatusChange={vi.fn()} />)
    expect(screen.getByText(/£500/)).toBeInTheDocument()
  })
})
