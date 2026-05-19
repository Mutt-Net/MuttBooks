import type { YTDSummary, TaxObligation } from '../types'
import styles from './DashboardView.module.css'

interface Props {
  summary: YTDSummary
  obligations: TaxObligation[]
}

function fmt(n: number): string {
  return `£${n.toLocaleString('en-GB', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
}

export function DashboardView({ summary, obligations }: Props) {
  const next = obligations.find(o => o.status === 'upcoming')

  return (
    <div className={styles.view}>
      <h1 className={styles.heading}>Dashboard</h1>

      <div className={styles.grid}>
        <div className={styles.card}>
          <span className={styles.label}>YTD Income</span>
          <span className={styles.value}>{fmt(summary.ytd_income)}</span>
        </div>
        <div className={styles.card}>
          <span className={styles.label}>YTD Expenses</span>
          <span className={styles.value}>{fmt(summary.ytd_expenses)}</span>
        </div>
        <div className={styles.card}>
          <span className={styles.label}>Mileage Allowance</span>
          <span className={styles.value}>{fmt(summary.ytd_mileage_allowance)}</span>
        </div>
        <div className={styles.card}>
          <span className={styles.label}>Outstanding Invoices</span>
          <span className={styles.value}>{summary.outstanding_invoices}</span>
        </div>
      </div>

      {next && (
        <div className={styles.obligation}>
          <span className={styles.label}>Next Tax Obligation</span>
          <span className={styles.obligationType}>{next.type}</span>
          <span className={styles.obligationDate}>{next.due_date}</span>
        </div>
      )}
    </div>
  )
}
