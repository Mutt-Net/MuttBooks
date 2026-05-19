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
