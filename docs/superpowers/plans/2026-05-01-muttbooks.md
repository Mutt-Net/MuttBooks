# MuttBooks Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build MuttBooks — a Flask/PostgreSQL/React business accounts service for a UK sole trader, exposing the MuttDash `/api/dashboard-summary` contract.

**Architecture:** Flask app factory pattern with SQLAlchemy models; routes split by domain into a `backend/routes/` package; React/TypeScript SPA (Vite) served as static files in production; dev proxy on port 5003.

**Tech Stack:** Python 3.12, Flask 3.0, Flask-SQLAlchemy, psycopg2-binary, pytest; React 18, TypeScript 5, Vite 5, Vitest, @testing-library/react, recharts.

---

## File Map

```
MuttBooks/
  run.py                               — entry point (create_app + seed + waitress)
  requirements.txt
  .env.example
  backend/
    __init__.py
    extensions.py                      — SQLAlchemy singleton
    models.py                          — Invoice, Expense, MileageLog, TaxObligation
    mileage.py                         — calculate_allowance() pure function
    seeder.py                          — seed_tax_obligations()
    app.py                             — create_app() factory
    routes/
      __init__.py                      — register_routes(app)
      invoices.py                      — /api/invoices (CRUD + sync)
      expenses.py                      — /api/expenses (CRUD)
      mileage.py                       — /api/mileage (list, create, ytd)
      obligations.py                   — /api/obligations (list, patch)
      summary.py                       — /api/summary
      dashboard.py                     — /api/dashboard-summary
    tests/
      __init__.py
      conftest.py
      test_models.py
      test_seeder.py
      test_mileage.py
      test_invoices.py
      test_expenses.py
      test_mileage_routes.py
      test_obligations.py
      test_summary.py
      test_dashboard.py
  frontend/
    index.html
    package.json
    tsconfig.json
    vite.config.ts
    src/
      css-modules.d.ts
      test-setup.ts
      main.tsx
      App.tsx
      App.module.css
      types.ts
      api.ts
      styles/
        theme.css
      components/
        NavSidebar.tsx
        NavSidebar.module.css
        __tests__/
          NavSidebar.test.tsx
      views/
        DashboardView.tsx
        DashboardView.module.css
        InvoicesView.tsx
        InvoicesView.module.css
        ExpensesView.tsx
        ExpensesView.module.css
        TaxCalendarView.tsx
        TaxCalendarView.module.css
        AnalyticsView.tsx
        AnalyticsView.module.css
        __tests__/
          DashboardView.test.tsx
          InvoicesView.test.tsx
          ExpensesView.test.tsx
          TaxCalendarView.test.tsx
          AnalyticsView.test.tsx
  docs/superpowers/
    specs/2026-05-01-muttbooks-design.md
    plans/2026-05-01-muttbooks.md      ← this file
```

---

### Task 1: Project scaffold

**Files:**
- Create: `requirements.txt`
- Create: `.env.example`
- Create: `backend/__init__.py`
- Create: `backend/extensions.py`

- [ ] **Step 1: Write requirements.txt**

```
flask==3.0.3
flask-cors==4.0.1
flask-sqlalchemy==3.1.1
psycopg2-binary==2.9.9
pytest==8.3.3
pytest-mock==3.14.0
python-dotenv==1.0.1
waitress==3.0.0
```

- [ ] **Step 2: Write .env.example**

```
DATABASE_URL=postgresql://user:password@localhost:5432/muttbooks
```

- [ ] **Step 3: Write backend/__init__.py**

```python
```
(empty file)

- [ ] **Step 4: Write backend/extensions.py**

```python
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
```

- [ ] **Step 5: Install dependencies**

Run: `pip install -r requirements.txt`
Expected: all packages install without error.

- [ ] **Step 6: Commit**

```bash
git add requirements.txt .env.example backend/__init__.py backend/extensions.py
git commit -m "chore: scaffold MuttBooks project

-MuttNET-"
```

---

### Task 2: Database models

**Files:**
- Create: `backend/models.py`
- Create: `backend/tests/__init__.py`
- Create: `backend/tests/conftest.py`
- Create: `backend/tests/test_models.py`

- [ ] **Step 1: Write the failing tests**

`backend/tests/__init__.py` — empty file.

`backend/tests/conftest.py`:
```python
import pytest
from backend.app import create_app
from backend.extensions import db as _db

@pytest.fixture
def app():
    application = create_app({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
    })
    with application.app_context():
        _db.create_all()
        yield application
        _db.session.remove()
        _db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def db(app):
    return _db
```

`backend/tests/test_models.py`:
```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest backend/tests/test_models.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'backend.app'` (app not yet created).

- [ ] **Step 3: Write backend/models.py**

```python
from datetime import datetime
from backend.extensions import db


class Invoice(db.Model):
    __tablename__ = 'invoices'

    id = db.Column(db.Integer, primary_key=True)
    client_name = db.Column(db.String(200), nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    status = db.Column(db.String(20), nullable=False, default='draft')
    issue_date = db.Column(db.Date, nullable=False)
    due_date = db.Column(db.Date, nullable=False)
    description = db.Column(db.Text)
    source = db.Column(db.String(100))
    external_id = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint('source', 'external_id', name='uq_invoice_source_external'),
    )

    def to_dict(self):
        return {
            'id': self.id,
            'client_name': self.client_name,
            'amount': float(self.amount),
            'status': self.status,
            'issue_date': self.issue_date.isoformat() if self.issue_date else None,
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'description': self.description,
            'source': self.source,
            'external_id': self.external_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }


class Expense(db.Model):
    __tablename__ = 'expenses'

    id = db.Column(db.Integer, primary_key=True)
    category = db.Column(db.String(100), nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    date = db.Column(db.Date, nullable=False)
    description = db.Column(db.Text)
    receipt_url = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'category': self.category,
            'amount': float(self.amount),
            'date': self.date.isoformat() if self.date else None,
            'description': self.description,
            'receipt_url': self.receipt_url,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }


class MileageLog(db.Model):
    __tablename__ = 'mileage_logs'

    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False)
    miles = db.Column(db.Numeric(8, 1), nullable=False)
    purpose = db.Column(db.String(300), nullable=False)
    calculated_allowance = db.Column(db.Numeric(8, 2), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'date': self.date.isoformat() if self.date else None,
            'miles': float(self.miles),
            'purpose': self.purpose,
            'calculated_allowance': float(self.calculated_allowance),
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }


class TaxObligation(db.Model):
    __tablename__ = 'tax_obligations'

    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.String(100), nullable=False)
    due_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='upcoming')
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'type': self.type,
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'status': self.status,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
```

- [ ] **Step 4: Write backend/app.py (minimal, enough for conftest)**

```python
import os
from flask import Flask
from flask_cors import CORS
from backend.extensions import db


def create_app(test_config=None):
    app = Flask(__name__, static_folder='../frontend/dist', static_url_path='')

    if test_config:
        app.config.update(test_config)
    else:
        db_url = os.environ.get('DATABASE_URL')
        if not db_url:
            raise RuntimeError('DATABASE_URL environment variable is not set')
        app.config['SQLALCHEMY_DATABASE_URI'] = db_url

    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    CORS(app)
    db.init_app(app)

    from backend.routes import register_routes
    register_routes(app)

    @app.route('/', defaults={'path': ''})
    @app.route('/<path:path>')
    def serve_frontend(path):
        return app.send_static_file('index.html')

    return app
```

Write `backend/routes/__init__.py` (stub, no blueprints yet):
```python
def register_routes(app):
    pass
```

- [ ] **Step 5: Run tests to verify they pass**

Run: `pytest backend/tests/test_models.py -v`
Expected: 5 tests PASS.

- [ ] **Step 6: Commit**

```bash
git add backend/models.py backend/app.py backend/routes/__init__.py backend/tests/__init__.py backend/tests/conftest.py backend/tests/test_models.py
git commit -m "feat: add database models with constraints

-MuttNET-"
```

---

### Task 3: Tax obligation seeder

**Files:**
- Create: `backend/seeder.py`
- Create: `backend/tests/test_seeder.py`

- [ ] **Step 1: Write the failing test**

`backend/tests/test_seeder.py`:
```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest backend/tests/test_seeder.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'backend.seeder'`.

- [ ] **Step 3: Write backend/seeder.py**

```python
from datetime import date
from backend.extensions import db
from backend.models import TaxObligation


def seed_tax_obligations():
    if TaxObligation.query.first():
        return

    today = date.today()
    for year in range(today.year, today.year + 3):
        obligations = [
            TaxObligation(
                type='Self Assessment',
                due_date=date(year, 1, 31),
                status='upcoming',
                notes=f'Self Assessment tax return — tax year {year - 2}/{year - 1}',
            ),
            TaxObligation(
                type='Payment on Account (1st)',
                due_date=date(year, 1, 31),
                status='upcoming',
                notes=f'First payment on account — {year}/{year + 1}',
            ),
            TaxObligation(
                type='Payment on Account (2nd)',
                due_date=date(year, 7, 31),
                status='upcoming',
                notes=f'Second payment on account — {year - 1}/{year}',
            ),
        ]
        for ob in obligations:
            db.session.add(ob)
    db.session.commit()
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest backend/tests/test_seeder.py -v`
Expected: 5 tests PASS.

- [ ] **Step 5: Commit**

```bash
git add backend/seeder.py backend/tests/test_seeder.py
git commit -m "feat: add tax obligation seeder for UK sole trader dates

-MuttNET-"
```

---

### Task 4: HMRC mileage allowance calculation

**Files:**
- Create: `backend/mileage.py`
- Create: `backend/tests/test_mileage.py`

- [ ] **Step 1: Write the failing tests**

`backend/tests/test_mileage.py`:
```python
from backend.mileage import calculate_allowance


def test_all_miles_at_lower_rate():
    # 100 miles, no prior miles → 100 × £0.45 = £45.00
    assert calculate_allowance(100.0, 0.0) == 45.00


def test_all_miles_at_upper_rate():
    # Already over 10,000 miles → all at £0.25
    assert calculate_allowance(100.0, 10000.0) == 25.00


def test_miles_spanning_tier_boundary():
    # 9,900 prior; 200 new → 100 at £0.45 + 100 at £0.25 = £45 + £25 = £70.00
    assert calculate_allowance(200.0, 9900.0) == 70.00


def test_exactly_at_tier_boundary_before():
    # 9,999 prior; 1 new → 1 at £0.45 = £0.45
    assert calculate_allowance(1.0, 9999.0) == 0.45


def test_exactly_at_tier_boundary_after():
    # 10,000 prior; 1 new → 1 at £0.25 = £0.25
    assert calculate_allowance(1.0, 10000.0) == 0.25


def test_zero_miles():
    assert calculate_allowance(0.0, 0.0) == 0.00


def test_result_rounded_to_pence():
    # 3 miles at lower rate = £1.35 (exact, no rounding needed — but checks float safety)
    assert calculate_allowance(3.0, 0.0) == 1.35
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest backend/tests/test_mileage.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'backend.mileage'`.

- [ ] **Step 3: Write backend/mileage.py**

```python
RATE_LOWER = 0.45
RATE_UPPER = 0.25
TIER_THRESHOLD = 10_000


def calculate_allowance(miles: float, ytd_miles_before: float) -> float:
    total_after = ytd_miles_before + miles
    if ytd_miles_before >= TIER_THRESHOLD:
        return round(miles * RATE_UPPER, 2)
    if total_after <= TIER_THRESHOLD:
        return round(miles * RATE_LOWER, 2)
    lower_miles = TIER_THRESHOLD - ytd_miles_before
    upper_miles = miles - lower_miles
    return round(lower_miles * RATE_LOWER + upper_miles * RATE_UPPER, 2)
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest backend/tests/test_mileage.py -v`
Expected: 7 tests PASS.

- [ ] **Step 5: Commit**

```bash
git add backend/mileage.py backend/tests/test_mileage.py
git commit -m "feat: add HMRC mileage allowance calculation with tier logic

-MuttNET-"
```

---

### Task 5: Invoice routes

**Files:**
- Create: `backend/routes/invoices.py`
- Create: `backend/tests/test_invoices.py`
- Modify: `backend/routes/__init__.py`

- [ ] **Step 1: Write the failing tests**

`backend/tests/test_invoices.py`:
```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest backend/tests/test_invoices.py -v`
Expected: FAIL with `404 NOT FOUND` (routes not registered).

- [ ] **Step 3: Write backend/routes/invoices.py**

```python
from flask import Blueprint, request, jsonify
from backend.extensions import db
from backend.models import Invoice
from datetime import date
from sqlalchemy.exc import IntegrityError

invoices_bp = Blueprint('invoices', __name__)

REQUIRED_SYNC_FIELDS = ['client_name', 'amount', 'issue_date', 'due_date', 'source', 'external_id']


@invoices_bp.route('/invoices', methods=['GET'])
def list_invoices():
    status = request.args.get('status')
    q = Invoice.query
    if status:
        q = q.filter_by(status=status)
    return jsonify([i.to_dict() for i in q.order_by(Invoice.issue_date.desc()).all()])


@invoices_bp.route('/invoices/sync', methods=['POST'])
def sync_invoice():
    data = request.get_json()
    for field in REQUIRED_SYNC_FIELDS:
        if not data or field not in data:
            return jsonify({'error': f'Missing required field: {field}'}), 400

    existing = Invoice.query.filter_by(
        source=data['source'], external_id=data['external_id']
    ).first()
    if existing:
        return jsonify({'error': 'Duplicate invoice'}), 409

    invoice = Invoice(
        client_name=data['client_name'],
        amount=data['amount'],
        status=data.get('status', 'draft'),
        issue_date=date.fromisoformat(data['issue_date']),
        due_date=date.fromisoformat(data['due_date']),
        description=data.get('description'),
        source=data['source'],
        external_id=data['external_id'],
    )
    db.session.add(invoice)
    db.session.commit()
    return jsonify(invoice.to_dict()), 201


@invoices_bp.route('/invoices/<int:invoice_id>', methods=['GET'])
def get_invoice(invoice_id):
    invoice = Invoice.query.get_or_404(invoice_id)
    return jsonify(invoice.to_dict())


@invoices_bp.route('/invoices/<int:invoice_id>', methods=['PATCH'])
def update_invoice(invoice_id):
    invoice = Invoice.query.get_or_404(invoice_id)
    data = request.get_json()
    if 'status' in data:
        invoice.status = data['status']
    db.session.commit()
    return jsonify(invoice.to_dict())
```

- [ ] **Step 4: Register invoices blueprint in backend/routes/__init__.py**

```python
def register_routes(app):
    from backend.routes.invoices import invoices_bp
    app.register_blueprint(invoices_bp, url_prefix='/api')
```

- [ ] **Step 5: Run tests to verify they pass**

Run: `pytest backend/tests/test_invoices.py -v`
Expected: 7 tests PASS.

- [ ] **Step 6: Commit**

```bash
git add backend/routes/invoices.py backend/routes/__init__.py backend/tests/test_invoices.py
git commit -m "feat: add invoice routes with sync deduplication

-MuttNET-"
```

---

### Task 6: Expense routes

**Files:**
- Create: `backend/routes/expenses.py`
- Create: `backend/tests/test_expenses.py`
- Modify: `backend/routes/__init__.py`

- [ ] **Step 1: Write the failing tests**

`backend/tests/test_expenses.py`:
```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest backend/tests/test_expenses.py -v`
Expected: FAIL with 404 (route not registered).

- [ ] **Step 3: Write backend/routes/expenses.py**

```python
from flask import Blueprint, request, jsonify
from backend.extensions import db
from backend.models import Expense
from datetime import date

expenses_bp = Blueprint('expenses', __name__)

REQUIRED_FIELDS = ['category', 'amount', 'date']


@expenses_bp.route('/expenses', methods=['GET'])
def list_expenses():
    category = request.args.get('category')
    date_from = request.args.get('from')
    date_to = request.args.get('to')
    q = Expense.query
    if category:
        q = q.filter_by(category=category)
    if date_from:
        q = q.filter(Expense.date >= date.fromisoformat(date_from))
    if date_to:
        q = q.filter(Expense.date <= date.fromisoformat(date_to))
    return jsonify([e.to_dict() for e in q.order_by(Expense.date.desc()).all()])


@expenses_bp.route('/expenses', methods=['POST'])
def create_expense():
    data = request.get_json()
    for field in REQUIRED_FIELDS:
        if not data or field not in data:
            return jsonify({'error': f'Missing required field: {field}'}), 400
    expense = Expense(
        category=data['category'],
        amount=data['amount'],
        date=date.fromisoformat(data['date']),
        description=data.get('description'),
        receipt_url=data.get('receipt_url'),
    )
    db.session.add(expense)
    db.session.commit()
    return jsonify(expense.to_dict()), 201


@expenses_bp.route('/expenses/<int:expense_id>', methods=['GET'])
def get_expense(expense_id):
    expense = Expense.query.get_or_404(expense_id)
    return jsonify(expense.to_dict())


@expenses_bp.route('/expenses/<int:expense_id>', methods=['DELETE'])
def delete_expense(expense_id):
    expense = Expense.query.get_or_404(expense_id)
    db.session.delete(expense)
    db.session.commit()
    return '', 204
```

- [ ] **Step 4: Register expenses blueprint in backend/routes/__init__.py**

```python
def register_routes(app):
    from backend.routes.invoices import invoices_bp
    from backend.routes.expenses import expenses_bp
    for bp in [invoices_bp, expenses_bp]:
        app.register_blueprint(bp, url_prefix='/api')
```

- [ ] **Step 5: Run tests to verify they pass**

Run: `pytest backend/tests/test_expenses.py -v`
Expected: 6 tests PASS.

- [ ] **Step 6: Commit**

```bash
git add backend/routes/expenses.py backend/routes/__init__.py backend/tests/test_expenses.py
git commit -m "feat: add expense routes

-MuttNET-"
```

---

### Task 7: Mileage routes

**Files:**
- Create: `backend/routes/mileage.py`
- Create: `backend/tests/test_mileage_routes.py`
- Modify: `backend/routes/__init__.py`

- [ ] **Step 1: Write the failing tests**

`backend/tests/test_mileage_routes.py`:
```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest backend/tests/test_mileage_routes.py -v`
Expected: FAIL with 404.

- [ ] **Step 3: Write backend/routes/mileage.py**

```python
from flask import Blueprint, request, jsonify
from backend.extensions import db
from backend.models import MileageLog
from backend.mileage import calculate_allowance
from datetime import date
from sqlalchemy import func

mileage_bp = Blueprint('mileage', __name__)

REQUIRED_FIELDS = ['date', 'miles', 'purpose']


def _ytd_miles_before(entry_date: date) -> float:
    if entry_date.month > 4 or (entry_date.month == 4 and entry_date.day >= 6):
        tax_year_start = date(entry_date.year, 4, 6)
    else:
        tax_year_start = date(entry_date.year - 1, 4, 6)
    result = db.session.query(func.sum(MileageLog.miles)).filter(
        MileageLog.date >= tax_year_start,
        MileageLog.date < entry_date,
    ).scalar()
    return float(result or 0)


@mileage_bp.route('/mileage', methods=['GET'])
def list_mileage():
    logs = MileageLog.query.order_by(MileageLog.date.desc()).all()
    return jsonify([m.to_dict() for m in logs])


@mileage_bp.route('/mileage', methods=['POST'])
def create_mileage():
    data = request.get_json()
    for field in REQUIRED_FIELDS:
        if not data or field not in data:
            return jsonify({'error': f'Missing required field: {field}'}), 400

    entry_date = date.fromisoformat(data['date'])
    miles = float(data['miles'])
    ytd_before = _ytd_miles_before(entry_date)
    allowance = calculate_allowance(miles, ytd_before)

    log = MileageLog(
        date=entry_date,
        miles=miles,
        purpose=data['purpose'],
        calculated_allowance=allowance,
    )
    db.session.add(log)
    db.session.commit()
    return jsonify(log.to_dict()), 201


@mileage_bp.route('/mileage/ytd', methods=['GET'])
def mileage_ytd():
    today = date.today()
    if today.month > 4 or (today.month == 4 and today.day >= 6):
        tax_year_start = date(today.year, 4, 6)
    else:
        tax_year_start = date(today.year - 1, 4, 6)
    logs = MileageLog.query.filter(MileageLog.date >= tax_year_start).all()
    return jsonify({
        'tax_year_start': tax_year_start.isoformat(),
        'total_miles': sum(float(m.miles) for m in logs),
        'total_allowance': sum(float(m.calculated_allowance) for m in logs),
    })
```

- [ ] **Step 4: Register mileage blueprint**

```python
def register_routes(app):
    from backend.routes.invoices import invoices_bp
    from backend.routes.expenses import expenses_bp
    from backend.routes.mileage import mileage_bp
    for bp in [invoices_bp, expenses_bp, mileage_bp]:
        app.register_blueprint(bp, url_prefix='/api')
```

- [ ] **Step 5: Run tests to verify they pass**

Run: `pytest backend/tests/test_mileage_routes.py -v`
Expected: 5 tests PASS.

- [ ] **Step 6: Commit**

```bash
git add backend/routes/mileage.py backend/routes/__init__.py backend/tests/test_mileage_routes.py
git commit -m "feat: add mileage routes with HMRC tier calculation

-MuttNET-"
```

---

### Task 8: Tax obligation routes

**Files:**
- Create: `backend/routes/obligations.py`
- Create: `backend/tests/test_obligations.py`
- Modify: `backend/routes/__init__.py`

- [ ] **Step 1: Write the failing tests**

`backend/tests/test_obligations.py`:
```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest backend/tests/test_obligations.py -v`
Expected: FAIL with 404.

- [ ] **Step 3: Write backend/routes/obligations.py**

```python
from flask import Blueprint, request, jsonify
from backend.extensions import db
from backend.models import TaxObligation

obligations_bp = Blueprint('obligations', __name__)


@obligations_bp.route('/obligations', methods=['GET'])
def list_obligations():
    status = request.args.get('status')
    q = TaxObligation.query
    if status:
        q = q.filter_by(status=status)
    return jsonify([o.to_dict() for o in q.order_by(TaxObligation.due_date).all()])


@obligations_bp.route('/obligations/<int:ob_id>', methods=['PATCH'])
def update_obligation(ob_id):
    ob = TaxObligation.query.get_or_404(ob_id)
    data = request.get_json()
    if 'status' in data:
        ob.status = data['status']
    if 'notes' in data:
        ob.notes = data['notes']
    db.session.commit()
    return jsonify(ob.to_dict())
```

- [ ] **Step 4: Register obligations blueprint**

```python
def register_routes(app):
    from backend.routes.invoices import invoices_bp
    from backend.routes.expenses import expenses_bp
    from backend.routes.mileage import mileage_bp
    from backend.routes.obligations import obligations_bp
    for bp in [invoices_bp, expenses_bp, mileage_bp, obligations_bp]:
        app.register_blueprint(bp, url_prefix='/api')
```

- [ ] **Step 5: Run tests to verify they pass**

Run: `pytest backend/tests/test_obligations.py -v`
Expected: 5 tests PASS.

- [ ] **Step 6: Commit**

```bash
git add backend/routes/obligations.py backend/routes/__init__.py backend/tests/test_obligations.py
git commit -m "feat: add tax obligation routes

-MuttNET-"
```

---

### Task 9: YTD summary route

**Files:**
- Create: `backend/routes/summary.py`
- Create: `backend/tests/test_summary.py`
- Modify: `backend/routes/__init__.py`

- [ ] **Step 1: Write the failing tests**

`backend/tests/test_summary.py`:
```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest backend/tests/test_summary.py -v`
Expected: FAIL with 404.

- [ ] **Step 3: Write backend/routes/summary.py**

```python
from flask import Blueprint, jsonify
from backend.extensions import db
from backend.models import Invoice, Expense, MileageLog
from datetime import date
from sqlalchemy import func

summary_bp = Blueprint('summary', __name__)


def _tax_year_start(today: date) -> date:
    if today.month > 4 or (today.month == 4 and today.day >= 6):
        return date(today.year, 4, 6)
    return date(today.year - 1, 4, 6)


@summary_bp.route('/summary', methods=['GET'])
def ytd_summary():
    today = date.today()
    tys = _tax_year_start(today)

    income = db.session.query(func.sum(Invoice.amount)).filter(
        Invoice.status == 'paid',
        Invoice.issue_date >= tys,
    ).scalar() or 0

    expenses = db.session.query(func.sum(Expense.amount)).filter(
        Expense.date >= tys,
    ).scalar() or 0

    logs = MileageLog.query.filter(MileageLog.date >= tys).all()
    mileage_allowance = sum(float(m.calculated_allowance) for m in logs)

    outstanding = Invoice.query.filter(
        Invoice.status.in_(['draft', 'sent', 'overdue'])
    ).count()

    return jsonify({
        'tax_year_start': tys.isoformat(),
        'ytd_income': float(income),
        'ytd_expenses': float(expenses),
        'ytd_mileage_allowance': mileage_allowance,
        'outstanding_invoices': outstanding,
    })
```

- [ ] **Step 4: Register summary blueprint**

```python
def register_routes(app):
    from backend.routes.invoices import invoices_bp
    from backend.routes.expenses import expenses_bp
    from backend.routes.mileage import mileage_bp
    from backend.routes.obligations import obligations_bp
    from backend.routes.summary import summary_bp
    for bp in [invoices_bp, expenses_bp, mileage_bp, obligations_bp, summary_bp]:
        app.register_blueprint(bp, url_prefix='/api')
```

- [ ] **Step 5: Run tests to verify they pass**

Run: `pytest backend/tests/test_summary.py -v`
Expected: 4 tests PASS.

- [ ] **Step 6: Commit**

```bash
git add backend/routes/summary.py backend/routes/__init__.py backend/tests/test_summary.py
git commit -m "feat: add YTD summary route

-MuttNET-"
```

---

### Task 10: Dashboard summary route (MuttDash contract)

**Files:**
- Create: `backend/routes/dashboard.py`
- Create: `backend/tests/test_dashboard.py`
- Modify: `backend/routes/__init__.py`

- [ ] **Step 1: Write the failing tests**

`backend/tests/test_dashboard.py`:
```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest backend/tests/test_dashboard.py -v`
Expected: FAIL with 404.

- [ ] **Step 3: Write backend/routes/dashboard.py**

```python
from flask import Blueprint, jsonify
from backend.models import Invoice, Expense, TaxObligation
from datetime import date, datetime, timedelta

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/dashboard-summary', methods=['GET'])
def dashboard_summary():
    today = date.today()
    alerts = []

    for inv in Invoice.query.filter_by(status='overdue').all():
        alerts.append({
            'title': f'Invoice #{inv.id} overdue',
            'detail': f'{inv.client_name} — £{float(inv.amount):.2f}',
            'severity': 'urgent',
        })

    cutoff = today + timedelta(days=14)
    for ob in TaxObligation.query.filter(
        TaxObligation.status == 'upcoming',
        TaxObligation.due_date <= cutoff,
        TaxObligation.due_date >= today,
    ).all():
        days = (ob.due_date - today).days
        alerts.append({
            'title': ob.type,
            'detail': f'Due in {days} day{"s" if days != 1 else ""}',
            'severity': 'critical',
        })

    paid = Invoice.query.filter_by(status='paid').order_by(Invoice.updated_at.desc()).limit(5).all()
    expenses = Expense.query.order_by(Expense.date.desc()).limit(5).all()

    recent = []
    for inv in paid:
        recent.append({
            'tool': 'MuttBooks',
            'text': f'Invoice paid — {inv.client_name} £{float(inv.amount):.2f}',
            'timestamp': inv.updated_at.isoformat() if inv.updated_at else '',
        })
    for exp in expenses:
        recent.append({
            'tool': 'MuttBooks',
            'text': f'{exp.category}: {exp.description or ""} £{float(exp.amount):.2f}'.strip(),
            'timestamp': datetime.combine(exp.date, datetime.min.time()).isoformat(),
        })
    recent.sort(key=lambda x: x['timestamp'], reverse=True)

    upcoming = TaxObligation.query.filter_by(status='upcoming').order_by(
        TaxObligation.due_date
    ).limit(10).all()

    return jsonify({
        'alerts': alerts,
        'recent': recent[:5],
        'upcoming': [{'title': o.type, 'date': o.due_date.isoformat()} for o in upcoming],
    })
```

- [ ] **Step 4: Register dashboard blueprint and add run.py**

`backend/routes/__init__.py`:
```python
def register_routes(app):
    from backend.routes.invoices import invoices_bp
    from backend.routes.expenses import expenses_bp
    from backend.routes.mileage import mileage_bp
    from backend.routes.obligations import obligations_bp
    from backend.routes.summary import summary_bp
    from backend.routes.dashboard import dashboard_bp
    for bp in [invoices_bp, expenses_bp, mileage_bp, obligations_bp, summary_bp, dashboard_bp]:
        app.register_blueprint(bp, url_prefix='/api')
```

`run.py` (project root):
```python
import os
from dotenv import load_dotenv

load_dotenv()

from backend.app import create_app
from backend.extensions import db
from backend.seeder import seed_tax_obligations

app = create_app()

with app.app_context():
    db.create_all()
    seed_tax_obligations()

if __name__ == '__main__':
    from waitress import serve
    serve(app, host='0.0.0.0', port=5003, threads=4)
```

- [ ] **Step 5: Run all backend tests to verify everything passes**

Run: `pytest backend/tests/ -v`
Expected: all tests PASS.

- [ ] **Step 6: Commit**

```bash
git add backend/routes/dashboard.py backend/routes/__init__.py backend/tests/test_dashboard.py run.py
git commit -m "feat: add dashboard-summary route completing MuttDash contract

-MuttNET-"
```

---

### Task 11: Frontend scaffold

**Files:**
- Create: `frontend/index.html`
- Create: `frontend/package.json`
- Create: `frontend/tsconfig.json`
- Create: `frontend/vite.config.ts`
- Create: `frontend/src/css-modules.d.ts`
- Create: `frontend/src/test-setup.ts`
- Create: `frontend/src/main.tsx`
- Create: `frontend/src/styles/theme.css`

- [ ] **Step 1: Write frontend/package.json**

```json
{
  "name": "muttbooks-frontend",
  "private": true,
  "version": "0.1.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "tsc && vite build",
    "test": "vitest run",
    "test:watch": "vitest"
  },
  "dependencies": {
    "react": "^18.3.1",
    "react-dom": "^18.3.1",
    "recharts": "^2.12.7"
  },
  "devDependencies": {
    "@testing-library/jest-dom": "^6.4.6",
    "@testing-library/react": "^16.0.0",
    "@types/react": "^18.3.3",
    "@types/react-dom": "^18.3.0",
    "@vitejs/plugin-react": "^4.3.1",
    "jsdom": "^24.1.1",
    "typescript": "^5.5.3",
    "vite": "^5.3.4",
    "vitest": "^2.0.4"
  }
}
```

- [ ] **Step 2: Write frontend/vite.config.ts**

```typescript
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/api': 'http://localhost:5003',
    },
  },
  test: {
    globals: true,
    environment: 'jsdom',
    setupFiles: ['./src/test-setup.ts'],
  },
})
```

- [ ] **Step 3: Write frontend/tsconfig.json**

```json
{
  "compilerOptions": {
    "target": "ES2020",
    "useDefineForClassFields": true,
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "skipLibCheck": true,
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "resolveJsonModule": true,
    "isolatedModules": true,
    "noEmit": true,
    "jsx": "react-jsx",
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noFallthroughCasesInSwitch": true
  },
  "include": ["src"]
}
```

- [ ] **Step 4: Write frontend/index.html**

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>MuttBooks</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
```

- [ ] **Step 5: Write support files**

`frontend/src/css-modules.d.ts`:
```typescript
declare module '*.module.css' {
  const classes: Record<string, string>
  export default classes
}
```

`frontend/src/test-setup.ts`:
```typescript
import '@testing-library/jest-dom'
```

`frontend/src/styles/theme.css`:
```css
:root {
  --color-bg:             #1A0808;
  --color-surface:        #1C1C1E;
  --color-surface-inset:  #2C1010;
  --color-divider:        #2C2C2E;
  --color-text-primary:   #FFFFFF;
  --color-text-secondary: #8E8E93;
  --color-accent:         #FF9F0A;
  --color-critical:       #FF453A;
  --color-urgent:         #FF9F0A;
  --color-success:        #30D158;
  --radius-card:          12px;
  --radius-tile:          10px;
}

* { box-sizing: border-box; margin: 0; padding: 0; }

body {
  background: var(--color-bg);
  color: var(--color-text-primary);
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  min-height: 100vh;
}
```

`frontend/src/main.tsx`:
```typescript
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { App } from './App'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>
)
```

- [ ] **Step 6: Install frontend dependencies**

```bash
cd frontend && npm install
```

Expected: `node_modules/` created, no errors.

- [ ] **Step 7: Run frontend tests (expect 0 tests but no errors)**

```bash
cd frontend && npm test
```

Expected: `No test files found` — the test runner starts without error.

- [ ] **Step 8: Commit**

```bash
git add frontend/
git commit -m "feat: scaffold MuttBooks frontend (Vite + React + TypeScript)

-MuttNET-"
```

---

### Task 12: Types and API client

**Files:**
- Create: `frontend/src/types.ts`
- Create: `frontend/src/api.ts`

- [ ] **Step 1: Write frontend/src/types.ts**

```typescript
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
```

- [ ] **Step 2: Write frontend/src/api.ts**

```typescript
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
```

- [ ] **Step 3: Verify TypeScript compiles**

Run: `cd frontend && npx tsc --noEmit`
Expected: no errors.

- [ ] **Step 4: Commit**

```bash
git add frontend/src/types.ts frontend/src/api.ts
git commit -m "feat: add frontend types and API client

-MuttNET-"
```

---

### Task 13: Dashboard view

**Files:**
- Create: `frontend/src/views/DashboardView.tsx`
- Create: `frontend/src/views/DashboardView.module.css`
- Create: `frontend/src/views/__tests__/DashboardView.test.tsx`

- [ ] **Step 1: Write the failing tests**

`frontend/src/views/__tests__/DashboardView.test.tsx`:
```typescript
import { render, screen } from '@testing-library/react'
import { describe, it, expect, vi } from 'vitest'
import { DashboardView } from '../DashboardView'
import type { YTDSummary, TaxObligation } from '../../types'

const mockSummary: YTDSummary = {
  tax_year_start: '2026-04-06',
  ytd_income: 5000,
  ytd_expenses: 1200,
  ytd_mileage_allowance: 450,
  outstanding_invoices: 3,
}

const mockObligations: TaxObligation[] = [
  { id: 1, type: 'Self Assessment', due_date: '2027-01-31', status: 'upcoming', notes: null },
]

describe('DashboardView', () => {
  it('renders YTD income', () => {
    render(<DashboardView summary={mockSummary} obligations={mockObligations} />)
    expect(screen.getByText(/£5,000/)).toBeInTheDocument()
  })

  it('renders outstanding invoices count', () => {
    render(<DashboardView summary={mockSummary} obligations={mockObligations} />)
    expect(screen.getByText(/3/)).toBeInTheDocument()
  })

  it('renders next tax obligation', () => {
    render(<DashboardView summary={mockSummary} obligations={mockObligations} />)
    expect(screen.getByText(/Self Assessment/)).toBeInTheDocument()
  })

  it('renders YTD expenses', () => {
    render(<DashboardView summary={mockSummary} obligations={mockObligations} />)
    expect(screen.getByText(/£1,200/)).toBeInTheDocument()
  })
})
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `cd frontend && npm test`
Expected: FAIL with `Cannot find module '../DashboardView'`.

- [ ] **Step 3: Write frontend/src/views/DashboardView.tsx**

```typescript
import type { YTDSummary, TaxObligation } from '../types'
import styles from './DashboardView.module.css'

interface Props {
  summary: YTDSummary
  obligations: TaxObligation[]
}

function fmt(n: number): string {
  return `£${n.toLocaleString('en-GB', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
}

export function DashboardView({ summary, obligations }: Props) {
  const next = obligations.find(o => o.status === 'upcoming')

  return (
    <div className={styles.view}>
      <h1 className={styles.heading}>Dashboard</h1>

      <div className={styles.grid}>
        <div className={styles.card}>
          <span className={styles.label}>YTD Income</span>
          <span className={styles.value}>{fmt(summary.ytd_income)}</span>
        </div>
        <div className={styles.card}>
          <span className={styles.label}>YTD Expenses</span>
          <span className={styles.value}>{fmt(summary.ytd_expenses)}</span>
        </div>
        <div className={styles.card}>
          <span className={styles.label}>Mileage Allowance</span>
          <span className={styles.value}>{fmt(summary.ytd_mileage_allowance)}</span>
        </div>
        <div className={styles.card}>
          <span className={styles.label}>Outstanding Invoices</span>
          <span className={styles.value}>{summary.outstanding_invoices}</span>
        </div>
      </div>

      {next && (
        <div className={styles.obligation}>
          <span className={styles.label}>Next Tax Obligation</span>
          <span className={styles.obligationType}>{next.type}</span>
          <span className={styles.obligationDate}>{next.due_date}</span>
        </div>
      )}
    </div>
  )
}
```

- [ ] **Step 4: Write frontend/src/views/DashboardView.module.css**

```css
.view { padding: 24px; }

.heading {
  font-size: 1.5rem;
  margin-bottom: 24px;
  color: var(--color-text-primary);
}

.grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 16px;
  margin-bottom: 24px;
}

.card {
  background: var(--color-surface);
  border-radius: var(--radius-card);
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.label {
  font-size: 0.75rem;
  color: var(--color-text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.value {
  font-size: 1.5rem;
  font-weight: 600;
  color: var(--color-accent);
}

.obligation {
  background: var(--color-surface);
  border-radius: var(--radius-card);
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 6px;
  max-width: 360px;
}

.obligationType {
  font-size: 1rem;
  font-weight: 500;
}

.obligationDate {
  font-size: 0.875rem;
  color: var(--color-text-secondary);
}
```

- [ ] **Step 5: Run tests to verify they pass**

Run: `cd frontend && npm test`
Expected: 4 DashboardView tests PASS.

- [ ] **Step 6: Commit**

```bash
git add frontend/src/views/DashboardView.tsx frontend/src/views/DashboardView.module.css frontend/src/views/__tests__/DashboardView.test.tsx
git commit -m "feat: add Dashboard view

-MuttNET-"
```

---

### Task 14: Invoices view

**Files:**
- Create: `frontend/src/views/InvoicesView.tsx`
- Create: `frontend/src/views/InvoicesView.module.css`
- Create: `frontend/src/views/__tests__/InvoicesView.test.tsx`

- [ ] **Step 1: Write the failing tests**

`frontend/src/views/__tests__/InvoicesView.test.tsx`:
```typescript
import { render, screen, fireEvent } from '@testing-library/react'
import { describe, it, expect, vi } from 'vitest'
import { InvoicesView } from '../InvoicesView'
import type { Invoice } from '../../types'

const mockInvoices: Invoice[] = [
  {
    id: 1, client_name: 'ACME Ltd', amount: 500, status: 'sent',
    issue_date: '2026-04-01', due_date: '2026-04-30',
    description: 'Service work', source: null, external_id: null,
  },
  {
    id: 2, client_name: 'Beta Corp', amount: 250, status: 'paid',
    issue_date: '2026-03-15', due_date: '2026-04-15',
    description: null, source: null, external_id: null,
  },
]

describe('InvoicesView', () => {
  it('renders client names', () => {
    render(<InvoicesView invoices={mockInvoices} onStatusChange={vi.fn()} />)
    expect(screen.getByText('ACME Ltd')).toBeInTheDocument()
    expect(screen.getByText('Beta Corp')).toBeInTheDocument()
  })

  it('renders status badges', () => {
    render(<InvoicesView invoices={mockInvoices} onStatusChange={vi.fn()} />)
    expect(screen.getByText('sent')).toBeInTheDocument()
    expect(screen.getByText('paid')).toBeInTheDocument()
  })

  it('renders invoice amounts', () => {
    render(<InvoicesView invoices={mockInvoices} onStatusChange={vi.fn()} />)
    expect(screen.getByText(/£500/)).toBeInTheDocument()
  })
})
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `cd frontend && npm test`
Expected: FAIL with `Cannot find module '../InvoicesView'`.

- [ ] **Step 3: Write frontend/src/views/InvoicesView.tsx**

```typescript
import type { Invoice } from '../types'
import styles from './InvoicesView.module.css'

interface Props {
  invoices: Invoice[]
  onStatusChange: (id: number, status: Invoice['status']) => void
}

const STATUS_NEXT: Record<Invoice['status'], Invoice['status']> = {
  draft: 'sent',
  sent: 'paid',
  paid: 'paid',
  overdue: 'paid',
}

export function InvoicesView({ invoices, onStatusChange }: Props) {
  return (
    <div className={styles.view}>
      <h1 className={styles.heading}>Invoices</h1>

      {invoices.length === 0 && (
        <p className={styles.empty}>No invoices.</p>
      )}

      <div className={styles.list}>
        {invoices.map(inv => (
          <div key={inv.id} className={styles.row}>
            <div className={styles.meta}>
              <span className={styles.client}>{inv.client_name}</span>
              <span className={styles.date}>{inv.issue_date}</span>
            </div>
            <span className={styles.amount}>£{inv.amount.toLocaleString('en-GB', { minimumFractionDigits: 2 })}</span>
            <span className={`${styles.badge} ${styles[inv.status]}`}>{inv.status}</span>
            {inv.status !== 'paid' && (
              <button
                className={styles.action}
                onClick={() => onStatusChange(inv.id, STATUS_NEXT[inv.status])}
              >
                Mark {STATUS_NEXT[inv.status]}
              </button>
            )}
          </div>
        ))}
      </div>
    </div>
  )
}
```

- [ ] **Step 4: Write frontend/src/views/InvoicesView.module.css**

```css
.view { padding: 24px; }

.heading { font-size: 1.5rem; margin-bottom: 24px; }

.empty { color: var(--color-text-secondary); }

.list { display: flex; flex-direction: column; gap: 8px; }

.row {
  background: var(--color-surface);
  border-radius: var(--radius-tile);
  padding: 16px;
  display: flex;
  align-items: center;
  gap: 16px;
}

.meta { flex: 1; display: flex; flex-direction: column; gap: 4px; }

.client { font-weight: 500; }

.date { font-size: 0.8rem; color: var(--color-text-secondary); }

.amount { font-weight: 600; min-width: 80px; text-align: right; }

.badge {
  font-size: 0.75rem;
  padding: 3px 10px;
  border-radius: 20px;
  text-transform: uppercase;
  font-weight: 600;
}

.draft   { background: var(--color-surface-inset); color: var(--color-text-secondary); }
.sent    { background: #1c3a5e; color: #4dabf7; }
.paid    { background: #1c3a2a; color: var(--color-success); }
.overdue { background: #3a1c1c; color: var(--color-critical); }

.action {
  background: var(--color-surface-inset);
  border: none;
  color: var(--color-accent);
  padding: 6px 12px;
  border-radius: var(--radius-tile);
  cursor: pointer;
  font-size: 0.8rem;
}
```

- [ ] **Step 5: Run tests to verify they pass**

Run: `cd frontend && npm test`
Expected: all tests PASS including new InvoicesView tests.

- [ ] **Step 6: Commit**

```bash
git add frontend/src/views/InvoicesView.tsx frontend/src/views/InvoicesView.module.css frontend/src/views/__tests__/InvoicesView.test.tsx
git commit -m "feat: add Invoices view with status badges

-MuttNET-"
```

---

### Task 15: Expenses + Mileage view

**Files:**
- Create: `frontend/src/views/ExpensesView.tsx`
- Create: `frontend/src/views/ExpensesView.module.css`
- Create: `frontend/src/views/__tests__/ExpensesView.test.tsx`

- [ ] **Step 1: Write the failing tests**

`frontend/src/views/__tests__/ExpensesView.test.tsx`:
```typescript
import { render, screen } from '@testing-library/react'
import { describe, it, expect, vi } from 'vitest'
import { ExpensesView } from '../ExpensesView'
import type { Expense, MileageLog, MileageYTD } from '../../types'

const mockExpenses: Expense[] = [
  { id: 1, category: 'tools', amount: 45.99, date: '2026-04-10', description: 'Socket set', receipt_url: null },
  { id: 2, category: 'office', amount: 12.00, date: '2026-04-01', description: null, receipt_url: null },
]

const mockMileage: MileageLog[] = [
  { id: 1, date: '2026-04-10', miles: 50, purpose: 'Site visit', calculated_allowance: 22.50 },
]

const mockYTD: MileageYTD = { tax_year_start: '2026-04-06', total_miles: 50, total_allowance: 22.50 }

describe('ExpensesView', () => {
  it('renders expense categories', () => {
    render(<ExpensesView expenses={mockExpenses} mileage={mockMileage} mileageYTD={mockYTD} onDeleteExpense={vi.fn()} onAddMileage={vi.fn()} />)
    expect(screen.getByText('tools')).toBeInTheDocument()
    expect(screen.getByText('office')).toBeInTheDocument()
  })

  it('renders mileage entry purpose', () => {
    render(<ExpensesView expenses={mockExpenses} mileage={mockMileage} mileageYTD={mockYTD} onDeleteExpense={vi.fn()} onAddMileage={vi.fn()} />)
    expect(screen.getByText('Site visit')).toBeInTheDocument()
  })

  it('renders mileage YTD allowance total', () => {
    render(<ExpensesView expenses={mockExpenses} mileage={mockMileage} mileageYTD={mockYTD} onDeleteExpense={vi.fn()} onAddMileage={vi.fn()} />)
    expect(screen.getByText(/£22.50/)).toBeInTheDocument()
  })
})
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `cd frontend && npm test`
Expected: FAIL with `Cannot find module '../ExpensesView'`.

- [ ] **Step 3: Write frontend/src/views/ExpensesView.tsx**

```typescript
import { useState } from 'react'
import type { Expense, MileageLog, MileageYTD } from '../types'
import styles from './ExpensesView.module.css'

interface Props {
  expenses: Expense[]
  mileage: MileageLog[]
  mileageYTD: MileageYTD
  onDeleteExpense: (id: number) => void
  onAddMileage: (entry: { date: string; miles: string; purpose: string }) => void
}

export function ExpensesView({ expenses, mileage, mileageYTD, onDeleteExpense, onAddMileage }: Props) {
  const [miles, setMiles] = useState({ date: '', miles: '', purpose: '' })

  const submitMileage = (e: React.FormEvent) => {
    e.preventDefault()
    if (!miles.date || !miles.miles || !miles.purpose) return
    onAddMileage(miles)
    setMiles({ date: '', miles: '', purpose: '' })
  }

  return (
    <div className={styles.view}>
      <h1 className={styles.heading}>Expenses</h1>

      <div className={styles.list}>
        {expenses.map(exp => (
          <div key={exp.id} className={styles.row}>
            <div className={styles.meta}>
              <span className={styles.category}>{exp.category}</span>
              {exp.description && <span className={styles.desc}>{exp.description}</span>}
              <span className={styles.date}>{exp.date}</span>
            </div>
            <span className={styles.amount}>£{exp.amount.toFixed(2)}</span>
            <button className={styles.del} onClick={() => onDeleteExpense(exp.id)}>×</button>
          </div>
        ))}
      </div>

      <h2 className={styles.subheading}>Mileage Log</h2>
      <div className={styles.ytd}>
        <span>YTD: {mileageYTD.total_miles.toFixed(1)} miles</span>
        <span className={styles.allowance}>£{mileageYTD.total_allowance.toFixed(2)} allowance</span>
      </div>

      <div className={styles.list}>
        {mileage.map(m => (
          <div key={m.id} className={styles.row}>
            <div className={styles.meta}>
              <span>{m.purpose}</span>
              <span className={styles.date}>{m.date}</span>
            </div>
            <span>{m.miles} miles</span>
            <span className={styles.amount}>£{m.calculated_allowance.toFixed(2)}</span>
          </div>
        ))}
      </div>

      <form className={styles.form} onSubmit={submitMileage}>
        <h3 className={styles.formTitle}>Add Mileage</h3>
        <input
          type="date" value={miles.date}
          onChange={e => setMiles(p => ({ ...p, date: e.target.value }))}
          className={styles.input} required
        />
        <input
          type="number" placeholder="Miles" value={miles.miles}
          onChange={e => setMiles(p => ({ ...p, miles: e.target.value }))}
          className={styles.input} step="0.1" min="0" required
        />
        <input
          type="text" placeholder="Purpose" value={miles.purpose}
          onChange={e => setMiles(p => ({ ...p, purpose: e.target.value }))}
          className={styles.input} required
        />
        <button type="submit" className={styles.submit}>Add</button>
      </form>
    </div>
  )
}
```

- [ ] **Step 4: Write frontend/src/views/ExpensesView.module.css**

```css
.view { padding: 24px; }

.heading { font-size: 1.5rem; margin-bottom: 24px; }

.subheading { font-size: 1.1rem; margin: 32px 0 12px; color: var(--color-accent); }

.list { display: flex; flex-direction: column; gap: 8px; margin-bottom: 16px; }

.row {
  background: var(--color-surface);
  border-radius: var(--radius-tile);
  padding: 14px 16px;
  display: flex;
  align-items: center;
  gap: 16px;
}

.meta { flex: 1; display: flex; flex-direction: column; gap: 2px; }

.category { font-weight: 500; text-transform: capitalize; }

.desc { font-size: 0.8rem; color: var(--color-text-secondary); }

.date { font-size: 0.75rem; color: var(--color-text-secondary); }

.amount { font-weight: 600; min-width: 70px; text-align: right; color: var(--color-accent); }

.allowance { color: var(--color-success); }

.del {
  background: none;
  border: none;
  color: var(--color-critical);
  cursor: pointer;
  font-size: 1.2rem;
  padding: 0 4px;
}

.ytd {
  display: flex;
  gap: 24px;
  margin-bottom: 16px;
  color: var(--color-text-secondary);
  font-size: 0.9rem;
}

.form {
  background: var(--color-surface);
  border-radius: var(--radius-card);
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 12px;
  max-width: 400px;
  margin-top: 24px;
}

.formTitle { font-size: 1rem; margin-bottom: 4px; }

.input {
  background: var(--color-surface-inset);
  border: 1px solid var(--color-divider);
  border-radius: var(--radius-tile);
  color: var(--color-text-primary);
  padding: 10px 12px;
  font-size: 0.9rem;
}

.submit {
  background: var(--color-accent);
  border: none;
  border-radius: var(--radius-tile);
  color: #000;
  font-weight: 600;
  padding: 10px;
  cursor: pointer;
}
```

- [ ] **Step 5: Run tests to verify they pass**

Run: `cd frontend && npm test`
Expected: all tests PASS.

- [ ] **Step 6: Commit**

```bash
git add frontend/src/views/ExpensesView.tsx frontend/src/views/ExpensesView.module.css frontend/src/views/__tests__/ExpensesView.test.tsx
git commit -m "feat: add Expenses + Mileage view

-MuttNET-"
```

---

### Task 16: Tax Calendar view

**Files:**
- Create: `frontend/src/views/TaxCalendarView.tsx`
- Create: `frontend/src/views/TaxCalendarView.module.css`
- Create: `frontend/src/views/__tests__/TaxCalendarView.test.tsx`

- [ ] **Step 1: Write the failing tests**

`frontend/src/views/__tests__/TaxCalendarView.test.tsx`:
```typescript
import { render, screen, fireEvent } from '@testing-library/react'
import { describe, it, expect, vi } from 'vitest'
import { TaxCalendarView } from '../TaxCalendarView'
import type { TaxObligation } from '../../types'

const mockObligations: TaxObligation[] = [
  { id: 1, type: 'Self Assessment', due_date: '2027-01-31', status: 'upcoming', notes: null },
  { id: 2, type: 'Payment on Account (2nd)', due_date: '2026-07-31', status: 'complete', notes: 'Paid' },
]

describe('TaxCalendarView', () => {
  it('renders obligation types', () => {
    render(<TaxCalendarView obligations={mockObligations} onMarkComplete={vi.fn()} />)
    expect(screen.getByText('Self Assessment')).toBeInTheDocument()
    expect(screen.getByText('Payment on Account (2nd)')).toBeInTheDocument()
  })

  it('renders due dates', () => {
    render(<TaxCalendarView obligations={mockObligations} onMarkComplete={vi.fn()} />)
    expect(screen.getByText('2027-01-31')).toBeInTheDocument()
  })

  it('calls onMarkComplete when mark complete clicked', () => {
    const onMarkComplete = vi.fn()
    render(<TaxCalendarView obligations={mockObligations} onMarkComplete={onMarkComplete} />)
    fireEvent.click(screen.getByRole('button', { name: /mark complete/i }))
    expect(onMarkComplete).toHaveBeenCalledWith(1)
  })

  it('does not show mark complete button for completed obligations', () => {
    render(<TaxCalendarView obligations={mockObligations} onMarkComplete={vi.fn()} />)
    const buttons = screen.queryAllByRole('button', { name: /mark complete/i })
    expect(buttons).toHaveLength(1)
  })
})
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `cd frontend && npm test`
Expected: FAIL with `Cannot find module '../TaxCalendarView'`.

- [ ] **Step 3: Write frontend/src/views/TaxCalendarView.tsx**

```typescript
import type { TaxObligation } from '../types'
import styles from './TaxCalendarView.module.css'

interface Props {
  obligations: TaxObligation[]
  onMarkComplete: (id: number) => void
}

function daysUntil(dateStr: string): number {
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  const due = new Date(dateStr)
  return Math.ceil((due.getTime() - today.getTime()) / (1000 * 60 * 60 * 24))
}

export function TaxCalendarView({ obligations, onMarkComplete }: Props) {
  const sorted = [...obligations].sort((a, b) => a.due_date.localeCompare(b.due_date))

  return (
    <div className={styles.view}>
      <h1 className={styles.heading}>Tax Calendar</h1>

      <div className={styles.list}>
        {sorted.map(ob => {
          const days = daysUntil(ob.due_date)
          const isUrgent = ob.status === 'upcoming' && days <= 14
          return (
            <div key={ob.id} className={`${styles.row} ${ob.status === 'complete' ? styles.complete : ''}`}>
              <div className={styles.meta}>
                <span className={styles.type}>{ob.type}</span>
                <span className={styles.date}>{ob.due_date}</span>
                {ob.notes && <span className={styles.notes}>{ob.notes}</span>}
              </div>
              {ob.status === 'upcoming' && (
                <span className={`${styles.countdown} ${isUrgent ? styles.urgent : ''}`}>
                  {days > 0 ? `${days}d` : 'Today'}
                </span>
              )}
              {ob.status === 'complete' && <span className={styles.done}>Done</span>}
              {ob.status === 'upcoming' && (
                <button className={styles.action} onClick={() => onMarkComplete(ob.id)}>
                  Mark complete
                </button>
              )}
            </div>
          )
        })}
      </div>
    </div>
  )
}
```

- [ ] **Step 4: Write frontend/src/views/TaxCalendarView.module.css**

```css
.view { padding: 24px; }

.heading { font-size: 1.5rem; margin-bottom: 24px; }

.list { display: flex; flex-direction: column; gap: 8px; }

.row {
  background: var(--color-surface);
  border-radius: var(--radius-tile);
  padding: 16px;
  display: flex;
  align-items: center;
  gap: 16px;
}

.complete { opacity: 0.5; }

.meta { flex: 1; display: flex; flex-direction: column; gap: 4px; }

.type { font-weight: 500; }

.date { font-size: 0.8rem; color: var(--color-text-secondary); }

.notes { font-size: 0.75rem; color: var(--color-text-secondary); }

.countdown {
  font-weight: 600;
  min-width: 40px;
  text-align: right;
  color: var(--color-text-secondary);
}

.urgent { color: var(--color-critical); }

.done { font-size: 0.8rem; color: var(--color-success); }

.action {
  background: var(--color-surface-inset);
  border: none;
  color: var(--color-accent);
  padding: 6px 12px;
  border-radius: var(--radius-tile);
  cursor: pointer;
  font-size: 0.8rem;
  white-space: nowrap;
}
```

- [ ] **Step 5: Run tests to verify they pass**

Run: `cd frontend && npm test`
Expected: all tests PASS.

- [ ] **Step 6: Commit**

```bash
git add frontend/src/views/TaxCalendarView.tsx frontend/src/views/TaxCalendarView.module.css frontend/src/views/__tests__/TaxCalendarView.test.tsx
git commit -m "feat: add Tax Calendar view with days-until countdown

-MuttNET-"
```

---

### Task 17: Analytics view

**Files:**
- Create: `frontend/src/views/AnalyticsView.tsx`
- Create: `frontend/src/views/AnalyticsView.module.css`
- Create: `frontend/src/views/__tests__/AnalyticsView.test.tsx`

- [ ] **Step 1: Write the failing tests**

`frontend/src/views/__tests__/AnalyticsView.test.tsx`:
```typescript
import { render, screen } from '@testing-library/react'
import { describe, it, expect, vi } from 'vitest'
import { AnalyticsView } from '../AnalyticsView'
import type { Invoice, Expense } from '../../types'

vi.mock('recharts', () => ({
  BarChart: ({ children }: { children: React.ReactNode }) => <div data-testid="bar-chart">{children}</div>,
  Bar: () => null,
  XAxis: () => null,
  YAxis: () => null,
  Tooltip: () => null,
  Legend: () => null,
  ResponsiveContainer: ({ children }: { children: React.ReactNode }) => <div>{children}</div>,
  PieChart: ({ children }: { children: React.ReactNode }) => <div data-testid="pie-chart">{children}</div>,
  Pie: () => null,
  Cell: () => null,
}))

const mockInvoices: Invoice[] = [
  { id: 1, client_name: 'A', amount: 500, status: 'paid', issue_date: '2026-04-10', due_date: '2026-04-30', description: null, source: null, external_id: null },
]

const mockExpenses: Expense[] = [
  { id: 1, category: 'tools', amount: 100, date: '2026-04-10', description: null, receipt_url: null },
  { id: 2, category: 'office', amount: 50, date: '2026-04-15', description: null, receipt_url: null },
]

describe('AnalyticsView', () => {
  it('renders the income vs expenses chart', () => {
    render(<AnalyticsView invoices={mockInvoices} expenses={mockExpenses} />)
    expect(screen.getByTestId('bar-chart')).toBeInTheDocument()
  })

  it('renders the expense category chart', () => {
    render(<AnalyticsView invoices={mockInvoices} expenses={mockExpenses} />)
    expect(screen.getByTestId('pie-chart')).toBeInTheDocument()
  })
})
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `cd frontend && npm test`
Expected: FAIL with `Cannot find module '../AnalyticsView'`.

- [ ] **Step 3: Write frontend/src/views/AnalyticsView.tsx**

```typescript
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, Legend, ResponsiveContainer,
  PieChart, Pie, Cell,
} from 'recharts'
import type { Invoice, Expense } from '../types'
import styles from './AnalyticsView.module.css'

interface Props {
  invoices: Invoice[]
  expenses: Expense[]
}

const CATEGORY_COLORS = ['#FF9F0A', '#30D158', '#4dabf7', '#FF453A', '#bf5af2', '#64d2ff']

function groupByMonth(invoices: Invoice[], expenses: Expense[]) {
  const months: Record<string, { month: string; income: number; expenses: number }> = {}
  for (const inv of invoices.filter(i => i.status === 'paid')) {
    const m = inv.issue_date.slice(0, 7)
    if (!months[m]) months[m] = { month: m, income: 0, expenses: 0 }
    months[m].income += inv.amount
  }
  for (const exp of expenses) {
    const m = exp.date.slice(0, 7)
    if (!months[m]) months[m] = { month: m, income: 0, expenses: 0 }
    months[m].expenses += exp.amount
  }
  return Object.values(months).sort((a, b) => a.month.localeCompare(b.month))
}

function groupByCategory(expenses: Expense[]) {
  const cats: Record<string, number> = {}
  for (const exp of expenses) {
    cats[exp.category] = (cats[exp.category] || 0) + exp.amount
  }
  return Object.entries(cats).map(([name, value]) => ({ name, value }))
}

export function AnalyticsView({ invoices, expenses }: Props) {
  const monthlyData = groupByMonth(invoices, expenses)
  const categoryData = groupByCategory(expenses)

  return (
    <div className={styles.view}>
      <h1 className={styles.heading}>Analytics</h1>

      <section className={styles.section}>
        <h2 className={styles.subheading}>Income vs Expenses by Month</h2>
        <ResponsiveContainer width="100%" height={280}>
          <BarChart data={monthlyData}>
            <XAxis dataKey="month" stroke="#8E8E93" tick={{ fontSize: 12 }} />
            <YAxis stroke="#8E8E93" tick={{ fontSize: 12 }} />
            <Tooltip contentStyle={{ background: '#1C1C1E', border: 'none' }} />
            <Legend />
            <Bar dataKey="income" fill="#30D158" name="Income" />
            <Bar dataKey="expenses" fill="#FF453A" name="Expenses" />
          </BarChart>
        </ResponsiveContainer>
      </section>

      <section className={styles.section}>
        <h2 className={styles.subheading}>Expenses by Category</h2>
        <ResponsiveContainer width="100%" height={280}>
          <PieChart>
            <Pie data={categoryData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={100} label>
              {categoryData.map((_, i) => (
                <Cell key={i} fill={CATEGORY_COLORS[i % CATEGORY_COLORS.length]} />
              ))}
            </Pie>
            <Tooltip contentStyle={{ background: '#1C1C1E', border: 'none' }} />
            <Legend />
          </PieChart>
        </ResponsiveContainer>
      </section>
    </div>
  )
}
```

- [ ] **Step 4: Write frontend/src/views/AnalyticsView.module.css**

```css
.view { padding: 24px; }

.heading { font-size: 1.5rem; margin-bottom: 24px; }

.section { margin-bottom: 40px; }

.subheading {
  font-size: 1rem;
  color: var(--color-text-secondary);
  margin-bottom: 16px;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}
```

- [ ] **Step 5: Run tests to verify they pass**

Run: `cd frontend && npm test`
Expected: all tests PASS.

- [ ] **Step 6: Commit**

```bash
git add frontend/src/views/AnalyticsView.tsx frontend/src/views/AnalyticsView.module.css frontend/src/views/__tests__/AnalyticsView.test.tsx
git commit -m "feat: add Analytics view with recharts bar + pie charts

-MuttNET-"
```

---

### Task 18: App assembly — NavSidebar and routing

**Files:**
- Create: `frontend/src/components/NavSidebar.tsx`
- Create: `frontend/src/components/NavSidebar.module.css`
- Create: `frontend/src/components/__tests__/NavSidebar.test.tsx`
- Create: `frontend/src/App.tsx`
- Create: `frontend/src/App.module.css`

- [ ] **Step 1: Write the failing NavSidebar test**

`frontend/src/components/__tests__/NavSidebar.test.tsx`:
```typescript
import { render, screen, fireEvent } from '@testing-library/react'
import { describe, it, expect, vi } from 'vitest'
import { NavSidebar } from '../NavSidebar'

type View = 'dashboard' | 'invoices' | 'expenses' | 'tax' | 'analytics'

describe('NavSidebar', () => {
  it('renders all nav items', () => {
    render(<NavSidebar active="dashboard" onNavigate={vi.fn()} />)
    expect(screen.getByText('Dashboard')).toBeInTheDocument()
    expect(screen.getByText('Invoices')).toBeInTheDocument()
    expect(screen.getByText('Expenses')).toBeInTheDocument()
    expect(screen.getByText('Tax Calendar')).toBeInTheDocument()
    expect(screen.getByText('Analytics')).toBeInTheDocument()
  })

  it('calls onNavigate with correct view when clicked', () => {
    const onNavigate = vi.fn()
    render(<NavSidebar active="dashboard" onNavigate={onNavigate} />)
    fireEvent.click(screen.getByText('Invoices'))
    expect(onNavigate).toHaveBeenCalledWith('invoices')
  })
})
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `cd frontend && npm test`
Expected: FAIL with `Cannot find module '../NavSidebar'`.

- [ ] **Step 3: Write frontend/src/components/NavSidebar.tsx**

```typescript
import styles from './NavSidebar.module.css'

type View = 'dashboard' | 'invoices' | 'expenses' | 'tax' | 'analytics'

const NAV_ITEMS: { view: View; label: string }[] = [
  { view: 'dashboard', label: 'Dashboard' },
  { view: 'invoices', label: 'Invoices' },
  { view: 'expenses', label: 'Expenses' },
  { view: 'tax', label: 'Tax Calendar' },
  { view: 'analytics', label: 'Analytics' },
]

interface Props {
  active: View
  onNavigate: (view: View) => void
}

export function NavSidebar({ active, onNavigate }: Props) {
  return (
    <nav className={styles.sidebar}>
      <div className={styles.brand}>MuttBooks</div>
      {NAV_ITEMS.map(item => (
        <button
          key={item.view}
          className={`${styles.item} ${active === item.view ? styles.active : ''}`}
          onClick={() => onNavigate(item.view)}
        >
          {item.label}
        </button>
      ))}
    </nav>
  )
}
```

- [ ] **Step 4: Write frontend/src/components/NavSidebar.module.css**

```css
.sidebar {
  width: 200px;
  background: var(--color-surface);
  display: flex;
  flex-direction: column;
  padding: 16px 8px;
  gap: 4px;
  min-height: 100vh;
  flex-shrink: 0;
}

.brand {
  font-size: 1.1rem;
  font-weight: 700;
  color: var(--color-accent);
  padding: 8px 12px 20px;
}

.item {
  background: none;
  border: none;
  color: var(--color-text-secondary);
  padding: 10px 12px;
  border-radius: var(--radius-tile);
  cursor: pointer;
  text-align: left;
  font-size: 0.9rem;
  transition: background 0.1s, color 0.1s;
}

.item:hover { background: var(--color-surface-inset); color: var(--color-text-primary); }

.active { background: var(--color-surface-inset); color: var(--color-accent); font-weight: 500; }
```

- [ ] **Step 5: Write frontend/src/App.tsx**

```typescript
import { useState, useEffect } from 'react'
import { api } from './api'
import type { YTDSummary, Invoice, Expense, MileageLog, MileageYTD, TaxObligation } from './types'
import { NavSidebar } from './components/NavSidebar'
import { DashboardView } from './views/DashboardView'
import { InvoicesView } from './views/InvoicesView'
import { ExpensesView } from './views/ExpensesView'
import { TaxCalendarView } from './views/TaxCalendarView'
import { AnalyticsView } from './views/AnalyticsView'
import './styles/theme.css'
import styles from './App.module.css'

type View = 'dashboard' | 'invoices' | 'expenses' | 'tax' | 'analytics'

interface AppState {
  summary: YTDSummary | null
  invoices: Invoice[]
  expenses: Expense[]
  mileage: MileageLog[]
  mileageYTD: MileageYTD | null
  obligations: TaxObligation[]
}

export function App() {
  const [view, setView] = useState<View>('dashboard')
  const [state, setState] = useState<AppState>({
    summary: null, invoices: [], expenses: [],
    mileage: [], mileageYTD: null, obligations: [],
  })
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    Promise.all([
      api.summary(),
      api.invoices(),
      api.expenses(),
      api.mileage(),
      api.mileageYTD(),
      api.obligations(),
    ])
      .then(([summary, invoices, expenses, mileage, mileageYTD, obligations]) =>
        setState({ summary, invoices, expenses, mileage, mileageYTD, obligations })
      )
      .catch(() => setError('Could not reach MuttBooks backend.'))
  }, [])

  const handleStatusChange = async (id: number, status: Invoice['status']) => {
    const updated = await api.patchInvoice(id, { status })
    setState(s => ({ ...s, invoices: s.invoices.map(i => i.id === id ? updated : i) }))
  }

  const handleDeleteExpense = async (id: number) => {
    await api.deleteExpense(id)
    setState(s => ({ ...s, expenses: s.expenses.filter(e => e.id !== id) }))
  }

  const handleAddMileage = async (entry: { date: string; miles: string; purpose: string }) => {
    const log = await api.createMileage({ date: entry.date, miles: parseFloat(entry.miles), purpose: entry.purpose })
    const ytd = await api.mileageYTD()
    setState(s => ({ ...s, mileage: [log, ...s.mileage], mileageYTD: ytd }))
  }

  const handleMarkComplete = async (id: number) => {
    const updated = await api.patchObligation(id, { status: 'complete' })
    setState(s => ({ ...s, obligations: s.obligations.map(o => o.id === id ? updated : o) }))
  }

  if (error) return <div className={styles.error}>{error}</div>
  if (!state.summary) return <div className={styles.loading}>Loading...</div>

  return (
    <div className={styles.shell}>
      <NavSidebar active={view} onNavigate={setView} />
      <main className={styles.main}>
        {view === 'dashboard' && (
          <DashboardView summary={state.summary} obligations={state.obligations} />
        )}
        {view === 'invoices' && (
          <InvoicesView invoices={state.invoices} onStatusChange={handleStatusChange} />
        )}
        {view === 'expenses' && state.mileageYTD && (
          <ExpensesView
            expenses={state.expenses}
            mileage={state.mileage}
            mileageYTD={state.mileageYTD}
            onDeleteExpense={handleDeleteExpense}
            onAddMileage={handleAddMileage}
          />
        )}
        {view === 'tax' && (
          <TaxCalendarView obligations={state.obligations} onMarkComplete={handleMarkComplete} />
        )}
        {view === 'analytics' && (
          <AnalyticsView invoices={state.invoices} expenses={state.expenses} />
        )}
      </main>
    </div>
  )
}
```

- [ ] **Step 6: Write frontend/src/App.module.css**

```css
.shell {
  display: flex;
  min-height: 100vh;
}

.main {
  flex: 1;
  overflow-y: auto;
}

.loading, .error {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100vh;
  color: var(--color-text-secondary);
}

.error { color: var(--color-critical); }
```

- [ ] **Step 7: Run all frontend tests**

Run: `cd frontend && npm test`
Expected: all tests PASS.

- [ ] **Step 8: Commit**

```bash
git add frontend/src/components/NavSidebar.tsx frontend/src/components/NavSidebar.module.css frontend/src/components/__tests__/NavSidebar.test.tsx frontend/src/App.tsx frontend/src/App.module.css
git commit -m "feat: assemble App with NavSidebar and state-based routing

-MuttNET-"
```

---

### Task 19: Build and smoke test

**Files:** No new files — verify build produces artifacts.

- [ ] **Step 1: Run full backend test suite**

Run: `pytest backend/tests/ -v`
Expected: all tests PASS. Note the total count.

- [ ] **Step 2: Build frontend**

Run: `cd frontend && npm run build`
Expected: `frontend/dist/` created with `index.html` and JS/CSS assets. Zero TypeScript errors.

- [ ] **Step 3: Start backend with a test database**

Set `DATABASE_URL` in a `.env` file (copy from `.env.example`, set a real PostgreSQL URL or SQLite for local smoke test).

For a quick SQLite smoke test:
```bash
DATABASE_URL=sqlite:///muttbooks_dev.db python run.py
```

Expected: `Serving on http://0.0.0.0:5003` — no errors.

- [ ] **Step 4: Verify frontend loads**

Open `http://localhost:5003` in a browser.
Expected: MuttBooks loads, Dashboard view appears, nav sidebar visible.

- [ ] **Step 5: Verify dashboard-summary contract**

Run: `curl http://localhost:5003/api/dashboard-summary`
Expected: JSON with `alerts`, `recent`, `upcoming` keys.

- [ ] **Step 6: Final commit**

```bash
git add .
git commit -m "feat: MuttBooks v1 complete — all backend routes, frontend views, and MuttDash contract

-MuttNET-"
```

---

## Self-Review Checklist

**Spec coverage:**

| Spec requirement | Task |
|---|---|
| Invoice model with source+external_id unique constraint | Task 2 |
| Expense model | Task 2 |
| MileageLog with calculated_allowance | Task 2 + Task 4 |
| TaxObligation with seeding | Task 2 + Task 3 |
| HMRC 45p/25p tier calculation | Task 4 |
| GET/POST/PATCH/sync invoices | Task 5 |
| GET/POST/DELETE expenses with filters | Task 6 |
| GET/POST mileage + YTD | Task 7 |
| GET/PATCH obligations | Task 8 |
| GET /api/summary (YTD figures) | Task 9 |
| GET /api/dashboard-summary (MuttDash contract) | Task 10 |
| Dashboard view | Task 13 |
| Invoices view with status badges | Task 14 |
| Expenses + Mileage view | Task 15 |
| Tax Calendar view with countdown | Task 16 |
| Analytics view with charts | Task 17 |
| App assembly + routing | Task 18 |
| Sync deduplication 409 | Task 5 |
| Overdue invoices → urgent alerts | Task 10 |
| Tax ≤14 days → critical alerts | Task 10 |
| MuttNET design tokens (orange accent #FF9F0A) | Tasks 11, 13–18 |
| pytest backend coverage | Tasks 2–10 |
| Vitest frontend coverage | Tasks 13–18 |

All requirements covered. No placeholders. Types, method names, and property names are consistent across all tasks.
