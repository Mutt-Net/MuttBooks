import { render, screen, fireEvent } from '@testing-library/react'
import { describe, it, expect, vi } from 'vitest'
import { TaxCalendarView } from '../TaxCalendarView'
import type { TaxObligation } from '../../types'

const mockObligations: TaxObligation[] = [
  { id: 1, type: 'Self Assessment', due_date: '2027-01-31', status: 'upcoming', notes: null },
  { id: 2, type: 'Payment on Account (2nd)', due_date: '2026-07-31', status: 'complete', notes: 'Paid' },
]

describe('TaxCalendarView', () => {
  it('renders obligation types', () => {
    render(<TaxCalendarView obligations={mockObligations} onMarkComplete={vi.fn()} />)
    expect(screen.getByText('Self Assessment')).toBeInTheDocument()
    expect(screen.getByText('Payment on Account (2nd)')).toBeInTheDocument()
  })

  it('renders due dates', () => {
    render(<TaxCalendarView obligations={mockObligations} onMarkComplete={vi.fn()} />)
    expect(screen.getByText('2027-01-31')).toBeInTheDocument()
  })

  it('calls onMarkComplete when mark complete clicked', () => {
    const onMarkComplete = vi.fn()
    render(<TaxCalendarView obligations={mockObligations} onMarkComplete={onMarkComplete} />)
    fireEvent.click(screen.getByRole('button', { name: /mark complete/i }))
    expect(onMarkComplete).toHaveBeenCalledWith(1)
  })

  it('does not show mark complete button for completed obligations', () => {
    render(<TaxCalendarView obligations={mockObligations} onMarkComplete={vi.fn()} />)
    const buttons = screen.queryAllByRole('button', { name: /mark complete/i })
    expect(buttons).toHaveLength(1)
  })
})
