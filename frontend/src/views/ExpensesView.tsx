import { useState } from 'react'
import type { Expense, MileageLog, MileageYTD } from '../types'
import styles from './ExpensesView.module.css'

interface Props {
  expenses: Expense[]
  mileage: MileageLog[]
  mileageYTD: MileageYTD
  onDeleteExpense: (id: number) => void
  onAddMileage: (entry: { date: string; miles: string; purpose: string }) => void
}

export function ExpensesView({ expenses, mileage, mileageYTD, onDeleteExpense, onAddMileage }: Props) {
  const [miles, setMiles] = useState({ date: '', miles: '', purpose: '' })

  const submitMileage = (e: React.FormEvent) => {
    e.preventDefault()
    if (!miles.date || !miles.miles || !miles.purpose) return
    onAddMileage(miles)
    setMiles({ date: '', miles: '', purpose: '' })
  }

  return (
    <div className={styles.view}>
      <h1 className={styles.heading}>Expenses</h1>

      <div className={styles.list}>
        {expenses.map(exp => (
          <div key={exp.id} className={styles.row}>
            <div className={styles.meta}>
              <span className={styles.category}>{exp.category}</span>
              {exp.description && <span className={styles.desc}>{exp.description}</span>}
              <span className={styles.date}>{exp.date}</span>
            </div>
            <span className={styles.amount}>£{exp.amount.toFixed(2)}</span>
            <button className={styles.del} onClick={() => onDeleteExpense(exp.id)}>×</button>
          </div>
        ))}
      </div>

      <h2 className={styles.subheading}>Mileage Log</h2>
      <div className={styles.ytd}>
        <span>YTD: {mileageYTD.total_miles.toFixed(1)} miles</span>
        <span className={styles.allowance}>£{mileageYTD.total_allowance.toFixed(2)} allowance</span>
      </div>

      <div className={styles.list}>
        {mileage.map(m => (
          <div key={m.id} className={styles.row}>
            <div className={styles.meta}>
              <span>{m.purpose}</span>
              <span className={styles.date}>{m.date}</span>
            </div>
            <span>{m.miles} miles</span>
            <span className={styles.amount}>£{m.calculated_allowance.toFixed(2)}</span>
          </div>
        ))}
      </div>

      <form className={styles.form} onSubmit={submitMileage}>
        <h3 className={styles.formTitle}>Add Mileage</h3>
        <input
          type="date" value={miles.date}
          onChange={e => setMiles(p => ({ ...p, date: e.target.value }))}
          className={styles.input} required
        />
        <input
          type="number" placeholder="Miles" value={miles.miles}
          onChange={e => setMiles(p => ({ ...p, miles: e.target.value }))}
          className={styles.input} step="0.1" min="0" required
        />
        <input
          type="text" placeholder="Purpose" value={miles.purpose}
          onChange={e => setMiles(p => ({ ...p, purpose: e.target.value }))}
          className={styles.input} required
        />
        <button type="submit" className={styles.submit}>Add</button>
      </form>
    </div>
  )
}
