export interface Invoice {
  id: number
  client_name: string
  amount: number
  status: 'draft' | 'sent' | 'paid' | 'overdue'
  issue_date: string
  due_date: string
  description: string | null
  source: string | null
  external_id: string | null
}

export interface Expense {
  id: number
  category: string
  amount: number
  date: string
  description: string | null
  receipt_url: string | null
}

export interface MileageLog {
  id: number
  date: string
  miles: number
  purpose: string
  calculated_allowance: number
}

export interface MileageYTD {
  tax_year_start: string
  total_miles: number
  total_allowance: number
}

export interface TaxObligation {
  id: number
  type: string
  due_date: string
  status: 'upcoming' | 'complete'
  notes: string | null
}

export interface YTDSummary {
  tax_year_start: string
  ytd_income: number
  ytd_expenses: number
  ytd_mileage_allowance: number
  outstanding_invoices: number
}
