import pytest
from datetime import date


def test_list_invoices_empty(client):
    resp = client.get('/api/invoices')
    assert resp.status_code == 200
    assert resp.get_json() == []


def test_sync_invoice_creates_record(client):
    payload = {
        'client_name': 'Test Client',
        'amount': '150.00',
        'issue_date': '2026-03-01',
        'due_date': '2026-03-31',
        'source': 'muttmotor',
        'external_id': 'inv-001',
    }
    resp = client.post('/api/invoices/sync', json=payload)
    assert resp.status_code == 201
    data = resp.get_json()
    assert data['client_name'] == 'Test Client'
    assert data['status'] == 'draft'


def test_sync_invoice_duplicate_returns_409(client):
    payload = {
        'client_name': 'Test Client',
        'amount': '150.00',
        'issue_date': '2026-03-01',
        'due_date': '2026-03-31',
        'source': 'muttmotor',
        'external_id': 'dup-001',
    }
    client.post('/api/invoices/sync', json=payload)
    resp = client.post('/api/invoices/sync', json=payload)
    assert resp.status_code == 409


def test_sync_invoice_missing_field_returns_400(client):
    resp = client.post('/api/invoices/sync', json={'client_name': 'Test'})
    assert resp.status_code == 400
    assert 'error' in resp.get_json()


def test_get_invoice(client):
    payload = {
        'client_name': 'Get Test',
        'amount': '75.00',
        'issue_date': '2026-04-01',
        'due_date': '2026-04-30',
        'source': 'muttmotor',
        'external_id': 'get-001',
    }
    created = client.post('/api/invoices/sync', json=payload).get_json()
    resp = client.get(f'/api/invoices/{created["id"]}')
    assert resp.status_code == 200
    assert resp.get_json()['client_name'] == 'Get Test'


def test_patch_invoice_status(client):
    payload = {
        'client_name': 'Patch Test',
        'amount': '200.00',
        'issue_date': '2026-05-01',
        'due_date': '2026-05-31',
        'source': 'muttmotor',
        'external_id': 'patch-001',
    }
    created = client.post('/api/invoices/sync', json=payload).get_json()
    resp = client.patch(f'/api/invoices/{created["id"]}', json={'status': 'sent'})
    assert resp.status_code == 200
    assert resp.get_json()['status'] == 'sent'


def test_list_invoices_filter_by_status(client):
    for ext_id, status in [('f-001', 'draft'), ('f-002', 'sent'), ('f-003', 'paid')]:
        client.post('/api/invoices/sync', json={
            'client_name': 'Filter Test', 'amount': '10.00',
            'issue_date': '2026-01-01', 'due_date': '2026-01-31',
            'source': 'test', 'external_id': ext_id, 'status': status,
        })
    resp = client.get('/api/invoices?status=sent')
    data = resp.get_json()
    assert len(data) == 1
    assert data[0]['status'] == 'sent'
