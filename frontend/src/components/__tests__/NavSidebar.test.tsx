import { render, screen, fireEvent } from '@testing-library/react'
import { describe, it, expect, vi } from 'vitest'
import { NavSidebar } from '../NavSidebar'

type View = 'dashboard' | 'invoices' | 'expenses' | 'tax' | 'analytics'

describe('NavSidebar', () => {
  it('renders all nav items', () => {
    render(<NavSidebar active="dashboard" onNavigate={vi.fn()} />)
    expect(screen.getByText('Dashboard')).toBeInTheDocument()
    expect(screen.getByText('Invoices')).toBeInTheDocument()
    expect(screen.getByText('Expenses')).toBeInTheDocument()
    expect(screen.getByText('Tax Calendar')).toBeInTheDocument()
    expect(screen.getByText('Analytics')).toBeInTheDocument()
  })

  it('calls onNavigate with correct view when clicked', () => {
    const onNavigate = vi.fn()
    render(<NavSidebar active="dashboard" onNavigate={onNavigate} />)
    fireEvent.click(screen.getByText('Invoices'))
    expect(onNavigate).toHaveBeenCalledWith('invoices')
  })
})
