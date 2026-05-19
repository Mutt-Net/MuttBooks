from datetime import date
from backend.models import TaxObligation
from backend.extensions import db


def _seed_obligation(db, ob_type='Self Assessment', due_date='2027-01-31'):
    ob = TaxObligation(type=ob_type, due_date=date.fromisoformat(due_date), status='upcoming')
    db.session.add(ob)
    db.session.commit()
    return ob


def test_list_obligations_empty(client):
    resp = client.get('/api/obligations')
    assert resp.status_code == 200
    assert resp.get_json() == []


def test_list_obligations(client, db):
    _seed_obligation(db)
    resp = client.get('/api/obligations')
    assert len(resp.get_json()) == 1


def test_list_obligations_filter_by_status(client, db):
    _seed_obligation(db, 'SA', '2027-01-31')
    ob = _seed_obligation(db, 'POA', '2027-07-31')
    db.session.execute(
        TaxObligation.__table__.update().where(TaxObligation.id == ob.id).values(status='complete')
    )
    db.session.commit()
    resp = client.get('/api/obligations?status=upcoming')
    data = resp.get_json()
    assert all(o['status'] == 'upcoming' for o in data)


def test_patch_obligation_mark_complete(client, db):
    ob = _seed_obligation(db)
    resp = client.patch(f'/api/obligations/{ob.id}', json={'status': 'complete'})
    assert resp.status_code == 200
    assert resp.get_json()['status'] == 'complete'


def test_patch_obligation_add_notes(client, db):
    ob = _seed_obligation(db)
    resp = client.patch(f'/api/obligations/{ob.id}', json={'notes': 'Filed via HMRC online'})
    assert resp.status_code == 200
    assert resp.get_json()['notes'] == 'Filed via HMRC online'
