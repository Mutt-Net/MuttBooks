import { render, screen } from '@testing-library/react'
import { describe, it, expect, vi } from 'vitest'
import { DashboardView } from '../DashboardView'
import type { YTDSummary, TaxObligation } from '../../types'

const mockSummary: YTDSummary = {
  tax_year_start: '2026-04-06',
  ytd_income: 5000,
  ytd_expenses: 1200,
  ytd_mileage_allowance: 450,
  outstanding_invoices: 3,
}

const mockObligations: TaxObligation[] = [
  { id: 1, type: 'Self Assessment', due_date: '2027-01-31', status: 'upcoming', notes: null },
]

describe('DashboardView', () => {
  it('renders YTD income', () => {
    render(<DashboardView summary={mockSummary} obligations={mockObligations} />)
    expect(screen.getByText(/£5,000/)).toBeInTheDocument()
  })

  it('renders outstanding invoices count', () => {
    render(<DashboardView summary={mockSummary} obligations={mockObligations} />)
    expect(screen.getByText('3')).toBeInTheDocument()
  })

  it('renders next tax obligation', () => {
    render(<DashboardView summary={mockSummary} obligations={mockObligations} />)
    expect(screen.getByText(/Self Assessment/)).toBeInTheDocument()
  })

  it('renders YTD expenses', () => {
    render(<DashboardView summary={mockSummary} obligations={mockObligations} />)
    expect(screen.getByText(/£1,200/)).toBeInTheDocument()
  })
})
