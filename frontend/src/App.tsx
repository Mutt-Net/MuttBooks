import { useState, useEffect } from 'react'
import { api } from './api'
import type { YTDSummary, Invoice, Expense, MileageLog, MileageYTD, TaxObligation } from './types'
import { NavSidebar } from './components/NavSidebar'
import { DashboardView } from './views/DashboardView'
import { InvoicesView } from './views/InvoicesView'
import { ExpensesView } from './views/ExpensesView'
import { TaxCalendarView } from './views/TaxCalendarView'
import { AnalyticsView } from './views/AnalyticsView'
import './styles/theme.css'
import styles from './App.module.css'

type View = 'dashboard' | 'invoices' | 'expenses' | 'tax' | 'analytics'

interface AppState {
  summary: YTDSummary | null
  invoices: Invoice[]
  expenses: Expense[]
  mileage: MileageLog[]
  mileageYTD: MileageYTD | null
  obligations: TaxObligation[]
}

export function App() {
  const [view, setView] = useState<View>('dashboard')
  const [state, setState] = useState<AppState>({
    summary: null, invoices: [], expenses: [],
    mileage: [], mileageYTD: null, obligations: [],
  })
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    Promise.all([
      api.summary(),
      api.invoices(),
      api.expenses(),
      api.mileage(),
      api.mileageYTD(),
      api.obligations(),
    ])
      .then(([summary, invoices, expenses, mileage, mileageYTD, obligations]) =>
        setState({ summary, invoices, expenses, mileage, mileageYTD, obligations })
      )
      .catch(() => setError('Could not reach MuttBooks backend.'))
  }, [])

  const handleStatusChange = async (id: number, status: Invoice['status']) => {
    const updated = await api.patchInvoice(id, { status })
    setState(s => ({ ...s, invoices: s.invoices.map(i => i.id === id ? updated : i) }))
  }

  const handleDeleteExpense = async (id: number) => {
    await api.deleteExpense(id)
    setState(s => ({ ...s, expenses: s.expenses.filter(e => e.id !== id) }))
  }

  const handleAddMileage = async (entry: { date: string; miles: string; purpose: string }) => {
    const log = await api.createMileage({ date: entry.date, miles: parseFloat(entry.miles), purpose: entry.purpose })
    const ytd = await api.mileageYTD()
    setState(s => ({ ...s, mileage: [log, ...s.mileage], mileageYTD: ytd }))
  }

  const handleMarkComplete = async (id: number) => {
    const updated = await api.patchObligation(id, { status: 'complete' })
    setState(s => ({ ...s, obligations: s.obligations.map(o => o.id === id ? updated : o) }))
  }

  if (error) return <div className={styles.error}>{error}</div>
  if (!state.summary) return <div className={styles.loading}>Loading...</div>

  return (
    <div className={styles.shell}>
      <NavSidebar active={view} onNavigate={setView} />
      <main className={styles.main}>
        {view === 'dashboard' && (
          <DashboardView summary={state.summary} obligations={state.obligations} />
        )}
        {view === 'invoices' && (
          <InvoicesView invoices={state.invoices} onStatusChange={handleStatusChange} />
        )}
        {view === 'expenses' && state.mileageYTD && (
          <ExpensesView
            expenses={state.expenses}
            mileage={state.mileage}
            mileageYTD={state.mileageYTD}
            onDeleteExpense={handleDeleteExpense}
            onAddMileage={handleAddMileage}
          />
        )}
        {view === 'tax' && (
          <TaxCalendarView obligations={state.obligations} onMarkComplete={handleMarkComplete} />
        )}
        {view === 'analytics' && (
          <AnalyticsView invoices={state.invoices} expenses={state.expenses} />
        )}
      </main>
    </div>
  )
}
