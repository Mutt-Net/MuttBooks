import type { Invoice, Expense, MileageLog, MileageYTD, TaxObligation, YTDSummary } from './types'

async function get<T>(path: string): Promise<T> {
  const resp = await fetch(path)
  if (!resp.ok) throw new Error(`${path} failed: ${resp.status}`)
  return resp.json() as Promise<T>
}

async function post<T>(path: string, body: unknown): Promise<T> {
  const resp = await fetch(path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
  if (!resp.ok) throw new Error(`POST ${path} failed: ${resp.status}`)
  return resp.json() as Promise<T>
}

async function patch<T>(path: string, body: unknown): Promise<T> {
  const resp = await fetch(path, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
  if (!resp.ok) throw new Error(`PATCH ${path} failed: ${resp.status}`)
  return resp.json() as Promise<T>
}

async function del(path: string): Promise<void> {
  const resp = await fetch(path, { method: 'DELETE' })
  if (!resp.ok) throw new Error(`DELETE ${path} failed: ${resp.status}`)
}

export const api = {
  summary: (): Promise<YTDSummary> => get('/api/summary'),
  invoices: (status?: string): Promise<Invoice[]> =>
    get(`/api/invoices${status ? `?status=${status}` : ''}`),
  patchInvoice: (id: number, body: Partial<Invoice>): Promise<Invoice> =>
    patch(`/api/invoices/${id}`, body),
  expenses: (params?: { category?: string; from?: string; to?: string }): Promise<Expense[]> => {
    const qs = new URLSearchParams(params as Record<string, string>).toString()
    return get(`/api/expenses${qs ? `?${qs}` : ''}`)
  },
  createExpense: (body: Omit<Expense, 'id' | 'receipt_url'>): Promise<Expense> =>
    post('/api/expenses', body),
  deleteExpense: (id: number): Promise<void> => del(`/api/expenses/${id}`),
  mileage: (): Promise<MileageLog[]> => get('/api/mileage'),
  createMileage: (body: Omit<MileageLog, 'id' | 'calculated_allowance'>): Promise<MileageLog> =>
    post('/api/mileage', body),
  mileageYTD: (): Promise<MileageYTD> => get('/api/mileage/ytd'),
  obligations: (status?: string): Promise<TaxObligation[]> =>
    get(`/api/obligations${status ? `?status=${status}` : ''}`),
  patchObligation: (id: number, body: Partial<TaxObligation>): Promise<TaxObligation> =>
    patch(`/api/obligations/${id}`, body),
}
