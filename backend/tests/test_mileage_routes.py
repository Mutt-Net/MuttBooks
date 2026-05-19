def test_list_mileage_empty(client):
    resp = client.get('/api/mileage')
    assert resp.status_code == 200
    assert resp.get_json() == []


def test_create_mileage_log(client):
    resp = client.post('/api/mileage', json={
        'date': '2026-04-10',
        'miles': '50.0',
        'purpose': 'Site visit',
    })
    assert resp.status_code == 201
    data = resp.get_json()
    assert data['miles'] == 50.0
    assert data['calculated_allowance'] == 22.5


def test_create_mileage_missing_field_returns_400(client):
    resp = client.post('/api/mileage', json={'date': '2026-04-10', 'miles': '10'})
    assert resp.status_code == 400


def test_mileage_allowance_applies_tier(client):
    # First log: 9,900 miles (lower rate → £4,455.00)
    client.post('/api/mileage', json={
        'date': '2026-04-10', 'miles': '9900', 'purpose': 'Long trip',
    })
    # Second log: 200 miles, spans boundary (100 at 45p + 100 at 25p = £70.00)
    resp = client.post('/api/mileage', json={
        'date': '2026-04-11', 'miles': '200', 'purpose': 'Another trip',
    })
    assert resp.status_code == 201
    assert resp.get_json()['calculated_allowance'] == 70.0


def test_mileage_ytd(client):
    client.post('/api/mileage', json={
        'date': '2026-04-10', 'miles': '100', 'purpose': 'Test',
    })
    resp = client.get('/api/mileage/ytd')
    assert resp.status_code == 200
    data = resp.get_json()
    assert data['total_miles'] == 100.0
    assert data['total_allowance'] == 45.0
    assert 'tax_year_start' in data
