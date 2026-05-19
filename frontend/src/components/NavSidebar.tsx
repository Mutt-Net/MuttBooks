import styles from './NavSidebar.module.css'

type View = 'dashboard' | 'invoices' | 'expenses' | 'tax' | 'analytics'

const NAV_ITEMS: { view: View; label: string }[] = [
  { view: 'dashboard', label: 'Dashboard' },
  { view: 'invoices', label: 'Invoices' },
  { view: 'expenses', label: 'Expenses' },
  { view: 'tax', label: 'Tax Calendar' },
  { view: 'analytics', label: 'Analytics' },
]

interface Props {
  active: View
  onNavigate: (view: View) => void
}

export function NavSidebar({ active, onNavigate }: Props) {
  return (
    <nav className={styles.sidebar}>
      <div className={styles.brand}>MuttBooks</div>
      {NAV_ITEMS.map(item => (
        <button
          key={item.view}
          className={`${styles.item} ${active === item.view ? styles.active : ''}`}
          onClick={() => onNavigate(item.view)}
        >
          {item.label}
        </button>
      ))}
    </nav>
  )
}
