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
