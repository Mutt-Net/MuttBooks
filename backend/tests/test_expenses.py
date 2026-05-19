def test_list_expenses_empty(client):
    resp = client.get('/api/expenses')
    assert resp.status_code == 200
    assert resp.get_json() == []


def test_create_expense(client):
    resp = client.post('/api/expenses', json={
        'category': 'tools',
        'amount': '45.99',
        'date': '2026-04-10',
        'description': 'Socket set',
    })
    assert resp.status_code == 201
    data = resp.get_json()
    assert data['category'] == 'tools'
    assert data['amount'] == 45.99


def test_create_expense_missing_field_returns_400(client):
    resp = client.post('/api/expenses', json={'category': 'tools'})
    assert resp.status_code == 400
    assert 'error' in resp.get_json()


def test_get_expense(client):
    created = client.post('/api/expenses', json={
        'category': 'office', 'amount': '12.00', 'date': '2026-04-01',
    }).get_json()
    resp = client.get(f'/api/expenses/{created["id"]}')
    assert resp.status_code == 200
    assert resp.get_json()['category'] == 'office'


def test_delete_expense(client):
    created = client.post('/api/expenses', json={
        'category': 'travel', 'amount': '30.00', 'date': '2026-04-05',
    }).get_json()
    resp = client.delete(f'/api/expenses/{created["id"]}')
    assert resp.status_code == 204
    assert client.get(f'/api/expenses/{created["id"]}').status_code == 404


def test_filter_expenses_by_category(client):
    for cat in ['tools', 'tools', 'office']:
        client.post('/api/expenses', json={'category': cat, 'amount': '10.00', 'date': '2026-04-01'})
    resp = client.get('/api/expenses?category=tools')
    assert len(resp.get_json()) == 2
