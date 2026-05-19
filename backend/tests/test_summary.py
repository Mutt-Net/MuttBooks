from datetime import date
from backend.models import Invoice, Expense, MileageLog
from backend.extensions import db


def _paid_invoice(db, amount, issue_date='2026-04-10'):
    inv = Invoice(
        client_name='Test', amount=amount, status='paid',
        issue_date=date.fromisoformat(issue_date),
        due_date=date.fromisoformat(issue_date),
    )
    db.session.add(inv)
    db.session.commit()
    return inv


def _expense(db, amount, exp_date='2026-04-15'):
    exp = Expense(category='tools', amount=amount, date=date.fromisoformat(exp_date))
    db.session.add(exp)
    db.session.commit()
    return exp


def test_summary_shape(client):
    resp = client.get('/api/summary')
    assert resp.status_code == 200
    data = resp.get_json()
    assert 'ytd_income' in data
    assert 'ytd_expenses' in data
    assert 'ytd_mileage_allowance' in data
    assert 'outstanding_invoices' in data
    assert 'tax_year_start' in data


def test_summary_ytd_income(client, db):
    _paid_invoice(db, 500.00)
    _paid_invoice(db, 250.00)
    data = client.get('/api/summary').get_json()
    assert data['ytd_income'] == 750.0


def test_summary_ytd_expenses(client, db):
    _expense(db, 100.00)
    _expense(db, 50.00)
    data = client.get('/api/summary').get_json()
    assert data['ytd_expenses'] == 150.0


def test_summary_outstanding_invoices(client, db):
    _paid_invoice(db, 100.00)
    inv = Invoice(
        client_name='Outstanding', amount=200.00, status='sent',
        issue_date=date(2026, 4, 1), due_date=date(2026, 4, 30),
    )
    db.session.add(inv)
    db.session.commit()
    data = client.get('/api/summary').get_json()
    assert data['outstanding_invoices'] == 1
