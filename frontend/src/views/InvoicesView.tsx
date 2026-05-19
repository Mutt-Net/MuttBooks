import type { Invoice } from '../types'
import styles from './InvoicesView.module.css'

interface Props {
  invoices: Invoice[]
  onStatusChange: (id: number, status: Invoice['status']) => void
}

const STATUS_NEXT: Record<Invoice['status'], Invoice['status']> = {
  draft: 'sent',
  sent: 'paid',
  paid: 'paid',
  overdue: 'paid',
}

export function InvoicesView({ invoices, onStatusChange }: Props) {
  return (
    <div className={styles.view}>
      <h1 className={styles.heading}>Invoices</h1>

      {invoices.length === 0 && (
        <p className={styles.empty}>No invoices.</p>
      )}

      <div className={styles.list}>
        {invoices.map(inv => (
          <div key={inv.id} className={styles.row}>
            <div className={styles.meta}>
              <span className={styles.client}>{inv.client_name}</span>
              <span className={styles.date}>{inv.issue_date}</span>
            </div>
            <span className={styles.amount}>£{inv.amount.toLocaleString('en-GB', { minimumFractionDigits: 2 })}</span>
            <span className={`${styles.badge} ${styles[inv.status]}`}>{inv.status}</span>
            {inv.status !== 'paid' && (
              <button
                className={styles.action}
                onClick={() => onStatusChange(inv.id, STATUS_NEXT[inv.status])}
              >
                Mark {STATUS_NEXT[inv.status]}
              </button>
            )}
          </div>
        ))}
      </div>
    </div>
  )
}
