import { render, screen } from '@testing-library/react'
import { describe, it, expect, vi } from 'vitest'
import { AnalyticsView } from '../AnalyticsView'
import type { Invoice, Expense } from '../../types'

vi.mock('recharts', () => ({
  BarChart: ({ children }: { children: React.ReactNode }) => <div data-testid="bar-chart">{children}</div>,
  Bar: () => null,
  XAxis: () => null,
  YAxis: () => null,
  Tooltip: () => null,
  Legend: () => null,
  ResponsiveContainer: ({ children }: { children: React.ReactNode }) => <div>{children}</div>,
  PieChart: ({ children }: { children: React.ReactNode }) => <div data-testid="pie-chart">{children}</div>,
  Pie: () => null,
  Cell: () => null,
}))

const mockInvoices: Invoice[] = [
  { id: 1, client_name: 'A', amount: 500, status: 'paid', issue_date: '2026-04-10', due_date: '2026-04-30', description: null, source: null, external_id: null },
]

const mockExpenses: Expense[] = [
  { id: 1, category: 'tools', amount: 100, date: '2026-04-10', description: null, receipt_url: null },
  { id: 2, category: 'office', amount: 50, date: '2026-04-15', description: null, receipt_url: null },
]

describe('AnalyticsView', () => {
  it('renders the income vs expenses chart', () => {
    render(<AnalyticsView invoices={mockInvoices} expenses={mockExpenses} />)
    expect(screen.getByTestId('bar-chart')).toBeInTheDocument()
  })

  it('renders the expense category chart', () => {
    render(<AnalyticsView invoices={mockInvoices} expenses={mockExpenses} />)
    expect(screen.getByTestId('pie-chart')).toBeInTheDocument()
  })
})
