import type { TaxObligation } from '../types'
import styles from './TaxCalendarView.module.css'

interface Props {
  obligations: TaxObligation[]
  onMarkComplete: (id: number) => void
}

function daysUntil(dateStr: string): number {
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  const due = new Date(dateStr)
  return Math.ceil((due.getTime() - today.getTime()) / (1000 * 60 * 60 * 24))
}

export function TaxCalendarView({ obligations, onMarkComplete }: Props) {
  const sorted = [...obligations].sort((a, b) => a.due_date.localeCompare(b.due_date))

  return (
    <div className={styles.view}>
      <h1 className={styles.heading}>Tax Calendar</h1>

      <div className={styles.list}>
        {sorted.map(ob => {
          const days = daysUntil(ob.due_date)
          const isUrgent = ob.status === 'upcoming' && days <= 14
          return (
            <div key={ob.id} className={`${styles.row} ${ob.status === 'complete' ? styles.complete : ''}`}>
              <div className={styles.meta}>
                <span className={styles.type}>{ob.type}</span>
                <span className={styles.date}>{ob.due_date}</span>
                {ob.notes && <span className={styles.notes}>{ob.notes}</span>}
              </div>
              {ob.status === 'upcoming' && (
                <span className={`${styles.countdown} ${isUrgent ? styles.urgent : ''}`}>
                  {days > 0 ? `${days}d` : 'Today'}
                </span>
              )}
              {ob.status === 'complete' && <span className={styles.done}>Done</span>}
              {ob.status === 'upcoming' && (
                <button className={styles.action} onClick={() => onMarkComplete(ob.id)}>
                  Mark complete
                </button>
              )}
            </div>
          )
        })}
      </div>
    </div>
  )
}
