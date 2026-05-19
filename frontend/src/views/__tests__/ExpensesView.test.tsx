import { render, screen } from '@testing-library/react'
import { describe, it, expect, vi } from 'vitest'
import { ExpensesView } from '../ExpensesView'
import type { Expense, MileageLog, MileageYTD } from '../../types'

const mockExpenses: Expense[] = [
  { id: 1, category: 'tools', amount: 45.99, date: '2026-04-10', description: 'Socket set', receipt_url: null },
  { id: 2, category: 'office', amount: 12.00, date: '2026-04-01', description: null, receipt_url: null },
]

const mockMileage: MileageLog[] = [
  { id: 1, date: '2026-04-10', miles: 50, purpose: 'Site visit', calculated_allowance: 22.50 },
]

const mockYTD: MileageYTD = { tax_year_start: '2026-04-06', total_miles: 50, total_allowance: 22.50 }

describe('ExpensesView', () => {
  it('renders expense categories', () => {
    render(<ExpensesView expenses={mockExpenses} mileage={mockMileage} mileageYTD={mockYTD} onDeleteExpense={vi.fn()} onAddMileage={vi.fn()} />)
    expect(screen.getByText('tools')).toBeInTheDocument()
    expect(screen.getByText('office')).toBeInTheDocument()
  })

  it('renders mileage entry purpose', () => {
    render(<ExpensesView expenses={mockExpenses} mileage={mockMileage} mileageYTD={mockYTD} onDeleteExpense={vi.fn()} onAddMileage={vi.fn()} />)
    expect(screen.getByText('Site visit')).toBeInTheDocument()
  })

  it('renders mileage YTD allowance total', () => {
    render(<ExpensesView expenses={mockExpenses} mileage={mockMileage} mileageYTD={mockYTD} onDeleteExpense={vi.fn()} onAddMileage={vi.fn()} />)
    expect(screen.getAllByText(/£22.50/).length).toBeGreaterThan(0)
  })
})
