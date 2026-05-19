from datetime import date, timedelta
from backend.models import Invoice, Expense, TaxObligation
from backend.extensions import db


def _overdue_invoice(db):
    inv = Invoice(
        client_name='Overdue Client', amount=300.00, status='overdue',
        issue_date=date(2026, 3, 1), due_date=date(2026, 3, 31),
    )
    db.session.add(inv)
    db.session.commit()
    return inv


def _near_obligation(db, days_from_now=7):
    ob = TaxObligation(
        type='Self Assessment',
        due_date=date.today() + timedelta(days=days_from_now),
        status='upcoming',
    )
    db.session.add(ob)
    db.session.commit()
    return ob


def test_dashboard_summary_shape(client):
    resp = client.get('/api/dashboard-summary')
    assert resp.status_code == 200
    data = resp.get_json()
    assert 'alerts' in data
    assert 'recent' in data
    assert 'upcoming' in data


def test_overdue_invoice_creates_urgent_alert(client, db):
    _overdue_invoice(db)
    data = client.get('/api/dashboard-summary').get_json()
    severities = [a['severity'] for a in data['alerts']]
    assert 'urgent' in severities


def test_near_obligation_creates_critical_alert(client, db):
    _near_obligation(db, days_from_now=7)
    data = client.get('/api/dashboard-summary').get_json()
    severities = [a['severity'] for a in data['alerts']]
    assert 'critical' in severities


def test_obligation_outside_14_days_not_in_alerts(client, db):
    _near_obligation(db, days_from_now=20)
    data = client.get('/api/dashboard-summary').get_json()
    critical = [a for a in data['alerts'] if a['severity'] == 'critical']
    assert len(critical) == 0


def test_upcoming_obligations_sorted_by_date(client, db):
    _near_obligation(db, days_from_now=30)
    _near_obligation(db, days_from_now=10)
    data = client.get('/api/dashboard-summary').get_json()
    dates = [u['date'] for u in data['upcoming']]
    assert dates == sorted(dates)


def test_recent_includes_paid_invoices(client, db):
    inv = Invoice(
        client_name='Paid Client', amount=100.00, status='paid',
        issue_date=date(2026, 4, 1), due_date=date(2026, 4, 30),
    )
    db.session.add(inv)
    db.session.commit()
    data = client.get('/api/dashboard-summary').get_json()
    assert len(data['recent']) > 0
