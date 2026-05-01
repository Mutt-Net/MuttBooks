# MuttBooks — Design Spec
**Date:** 2026-05-01
**Status:** Approved
**Stack:** React/TypeScript (Vite) + Flask/Python + PostgreSQL
**Access:** Local network (home); remote access deferred

---

## Overview

MuttBooks is the business accounts service for MuttNET. It tracks income and expenses, manages invoices synced from external tools (initially the mobile mechanics tool), logs mileage for HMRC claims, and maintains a UK sole trader tax obligation calendar. It surfaces alerts and upcoming obligations to MuttDash via the standard `/api/dashboard-summary` contract.

---

## Architecture

Standalone Flask service on port 5003. PostgreSQL database. React/TypeScript SPA (Vite) served as static files by Flask in production. Dev proxy routes `/api/*` to Flask on port 5003.

The mechanics tool will POST invoice data to a sync endpoint. MuttDash polls `/api/dashboard-summary` at page load. No shared database with other tools.

**Port allocation:**
| Service | Port |
|---|---|
| MuttDash | 5000 |
| MuttMotor | 5001 |
| MuttBooks | 5003 |

---

## Data Models

### Invoice
| Field | Type | Notes |
|---|---|---|
| id | Integer PK | |
| client_name | String(200) | |
| amount | Numeric(10,2) | |
| status | String(20) | draft / sent / paid / overdue |
| issue_date | Date | |
| due_date | Date | |
| description | Text | |
| source | String(100) | originating tool identifier |
| external_id | String(100) | unique per source, prevents duplicate syncs |
| created_at | DateTime | |
| updated_at | DateTime | |

Unique constraint on `(source, external_id)`.

### Expense
| Field | Type | Notes |
|---|---|---|
| id | Integer PK | |
| category | String(100) | e.g. tools, office, travel, subscriptions |
| amount | Numeric(10,2) | |
| date | Date | |
| description | Text | |
| receipt_url | String(500) | optional file upload path |
| created_at | DateTime | |

### MileageLog
| Field | Type | Notes |
|---|---|---|
| id | Integer PK | |
| date | Date | |
| miles | Numeric(8,1) | |
| purpose | String(300) | |
| calculated_allowance | Numeric(8,2) | auto-computed: 45p/mile ≤10,000; 25p/mile after |
| created_at | DateTime | |

Cumulative mileage tracked in application logic to apply the correct HMRC rate tier.

### TaxObligation
| Field | Type | Notes |
|---|---|---|
| id | Integer PK | |
| type | String(100) | e.g. "Self Assessment", "Payment on Account" |
| due_date | Date | |
| status | String(20) | upcoming / complete |
| notes | Text | optional |
| created_at | DateTime | |

Pre-seeded on first run with standard UK sole trader dates rolling forward annually:
- 31 January — Self Assessment filing + first Payment on Account
- 31 July — Second Payment on Account

---

## API Endpoints

### MuttDash Contract
```
GET /api/dashboard-summary
```
Response:
- `alerts`: overdue invoices → severity `urgent`; tax obligations due ≤14 days → severity `critical`
- `recent`: last 5 transactions (invoices marked paid + expenses added), newest first
- `upcoming`: next 10 tax obligations by due date

### Invoices
```
GET  /api/invoices              — list, filterable by status
POST /api/invoices/sync         — receive sync from mechanics tool (deduplicates on source+external_id)
GET  /api/invoices/<id>
PATCH /api/invoices/<id>        — update status
```

### Expenses
```
GET  /api/expenses              — list, filterable by category/date range
POST /api/expenses
GET  /api/expenses/<id>
DELETE /api/expenses/<id>
```

### Mileage
```
GET  /api/mileage               — list
POST /api/mileage
GET  /api/mileage/ytd           — year-to-date miles + total allowance
```

### Tax Obligations
```
GET   /api/obligations          — list, filterable by status
PATCH /api/obligations/<id>     — mark complete
```

### Summary
```
GET /api/summary                — YTD income, expenses, mileage allowance, outstanding invoice count
```

---

## Error Handling

- Sync endpoint returns `409 Conflict` on duplicate `(source, external_id)`
- All endpoints return `{"error": "..."}` JSON on failure
- Postgres connection failure → `503 Service Unavailable`
- Missing required fields → `400 Bad Request` with field name in error

---

## Frontend Views

Single-page React/TypeScript app (Vite). Five views via client-side routing.

| View | Content |
|---|---|
| Dashboard | YTD income vs expenses summary card; outstanding invoices count; next tax obligation; recent activity feed |
| Invoices | Filterable list by status; invoice detail panel; status badge (draft/sent/paid/overdue) |
| Expenses | List with category filter; add expense form; mileage log table with YTD allowance total |
| Tax Calendar | Obligation list sorted by due date; days-until countdown; mark complete action |
| Analytics | Income vs expense bar chart by month; expense breakdown by category pie/donut |

---

## Visual Design

Matches MuttNET design language:

| Token | Value |
|---|---|
| Background | `#1A0808` |
| Surface | `#1C1C1E` |
| Surface inset | `#2C1010` |
| Divider | `#2C2C2E` |
| Primary text | `#FFFFFF` |
| Secondary text | `#8E8E93` |
| MuttBooks accent | `#FF9F0A` |
| Critical | `#FF453A` |
| Urgent | `#FF9F0A` |
| Info / Success | `#30D158` |

Border radius: 12px cards, 10px tiles/rows.

---

## Testing

**Backend (pytest):**
- Model validation and constraints
- Invoice sync deduplication (409 on repeat external_id)
- Tax obligation seeding logic
- Mileage allowance tier calculation (45p vs 25p boundary)
- All route happy paths and error cases

**Frontend (Vitest + React Testing Library):**
- Per-component tests matching MuttDash pattern
- Dashboard summary card rendering
- Invoice status badge rendering
- Mileage YTD calculation display

---

## MuttDash Registration

Already registered in `config/tools.json`:
```json
{ "id": "muttbooks", "name": "MuttBooks", "url": "http://192.168.0.1:5003", "color": "#FF9F0A" }
```
URL requires updating once deployment IP is finalised.

---

## Out of Scope (this spec)

- VAT returns (not VAT registered)
- Invoice generation / PDF export (mechanics tool handles its own invoices)
- Multi-user / authentication
- Remote access
- Mobile-responsive layout (handled in implementation)
