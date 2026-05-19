import {
  BarChart, Bar, XAxis, YAxis, Tooltip, Legend, ResponsiveContainer,
  PieChart, Pie, Cell,
} from 'recharts'
import type { Invoice, Expense } from '../types'
import styles from './AnalyticsView.module.css'

interface Props {
  invoices: Invoice[]
  expenses: Expense[]
}

const CATEGORY_COLORS = ['#FF9F0A', '#30D158', '#4dabf7', '#FF453A', '#bf5af2', '#64d2ff']

function groupByMonth(invoices: Invoice[], expenses: Expense[]) {
  const months: Record<string, { month: string; income: number; expenses: number }> = {}
  for (const inv of invoices.filter(i => i.status === 'paid')) {
    const m = inv.issue_date.slice(0, 7)
    if (!months[m]) months[m] = { month: m, income: 0, expenses: 0 }
    months[m].income += inv.amount
  }
  for (const exp of expenses) {
    const m = exp.date.slice(0, 7)
    if (!months[m]) months[m] = { month: m, income: 0, expenses: 0 }
    months[m].expenses += exp.amount
  }
  return Object.values(months).sort((a, b) => a.month.localeCompare(b.month))
}

function groupByCategory(expenses: Expense[]) {
  const cats: Record<string, number> = {}
  for (const exp of expenses) {
    cats[exp.category] = (cats[exp.category] || 0) + exp.amount
  }
  return Object.entries(cats).map(([name, value]) => ({ name, value }))
}

export function AnalyticsView({ invoices, expenses }: Props) {
  const monthlyData = groupByMonth(invoices, expenses)
  const categoryData = groupByCategory(expenses)

  return (
    <div className={styles.view}>
      <h1 className={styles.heading}>Analytics</h1>

      <section className={styles.section}>
        <h2 className={styles.subheading}>Income vs Expenses by Month</h2>
        <ResponsiveContainer width="100%" height={280}>
          <BarChart data={monthlyData}>
            <XAxis dataKey="month" stroke="#8E8E93" tick={{ fontSize: 12 }} />
            <YAxis stroke="#8E8E93" tick={{ fontSize: 12 }} />
            <Tooltip contentStyle={{ background: '#1C1C1E', border: 'none' }} />
            <Legend />
            <Bar dataKey="income" fill="#30D158" name="Income" />
            <Bar dataKey="expenses" fill="#FF453A" name="Expenses" />
          </BarChart>
        </ResponsiveContainer>
      </section>

      <section className={styles.section}>
        <h2 className={styles.subheading}>Expenses by Category</h2>
        <ResponsiveContainer width="100%" height={280}>
          <PieChart>
            <Pie data={categoryData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={100} label>
              {categoryData.map((_, i) => (
                <Cell key={i} fill={CATEGORY_COLORS[i % CATEGORY_COLORS.length]} />
              ))}
            </Pie>
            <Tooltip contentStyle={{ background: '#1C1C1E', border: 'none' }} />
            <Legend />
          </PieChart>
        </ResponsiveContainer>
      </section>
    </div>
  )
}
