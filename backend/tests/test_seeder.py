from datetime import date
from backend.seeder import seed_tax_obligations
from backend.models import TaxObligation


def test_seeder_creates_obligations(db):
    seed_tax_obligations()
    obligations = TaxObligation.query.all()
    assert len(obligations) > 0


def test_seeder_includes_self_assessment(db):
    seed_tax_obligations()
    types = [o.type for o in TaxObligation.query.all()]
    assert 'Self Assessment' in types


def test_seeder_includes_payment_on_account(db):
    seed_tax_obligations()
    types = [o.type for o in TaxObligation.query.all()]
    assert any('Payment on Account' in t for t in types)


def test_seeder_is_idempotent(db):
    seed_tax_obligations()
    count_first = TaxObligation.query.count()
    seed_tax_obligations()
    count_second = TaxObligation.query.count()
    assert count_first == count_second


def test_seeder_obligations_have_future_dates(db):
    seed_tax_obligations()
    today = date.today()
    upcoming = TaxObligation.query.filter(TaxObligation.due_date >= today).all()
    assert len(upcoming) > 0
