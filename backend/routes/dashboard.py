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
