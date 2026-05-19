import pytest
from datetime import date, datetime
from backend.models import Invoice, Expense, MileageLog, TaxObligation
from sqlalchemy.exc import IntegrityError


def test_invoice_to_dict(db):
    inv = Invoice(
        client_name='ACME Ltd',
        amount=100.00,
        status='draft',
        issue_date=date(2026, 1, 1),
        due_date=date(2026, 1, 31),
        source='muttmotor',
        external_id='inv-001',
    )
    db.session.add(inv)
    db.session.commit()
    d = inv.to_dict()
    assert d['client_name'] == 'ACME Ltd'
    assert d['amount'] == 100.0
    assert d['status'] == 'draft'
    assert d['issue_date'] == '2026-01-01'


def test_invoice_unique_source_external_id(db):
    inv1 = Invoice(
        client_name='ACME', amount=50, status='draft',
        issue_date=date(2026, 1, 1), due_date=date(2026, 1, 31),
        source='muttmotor', external_id='dup-001',
    )
    inv2 = Invoice(
        client_name='ACME', amount=50, status='draft',
        issue_date=date(2026, 1, 1), due_date=date(2026, 1, 31),
        source='muttmotor', external_id='dup-001',
    )
    db.session.add(inv1)
    db.session.commit()
    db.session.add(inv2)
    with pytest.raises(IntegrityError):
        db.session.commit()


def test_expense_to_dict(db):
    exp = Expense(category='tools', amount=25.00, date=date(2026, 3, 1))
    db.session.add(exp)
    db.session.commit()
    d = exp.to_dict()
    assert d['category'] == 'tools'
    assert d['amount'] == 25.0
    assert d['date'] == '2026-03-01'


def test_mileage_log_to_dict(db):
    log = MileageLog(
        date=date(2026, 4, 10),
        miles=50.0,
        purpose='Site visit',
        calculated_allowance=22.50,
    )
    db.session.add(log)
    db.session.commit()
    d = log.to_dict()
    assert d['miles'] == 50.0
    assert d['calculated_allowance'] == 22.5


def test_tax_obligation_to_dict(db):
    ob = TaxObligation(type='Self Assessment', due_date=date(2027, 1, 31), status='upcoming')
    db.session.add(ob)
    db.session.commit()
    d = ob.to_dict()
    assert d['type'] == 'Self Assessment'
    assert d['due_date'] == '2027-01-31'
    assert d['status'] == 'upcoming'
