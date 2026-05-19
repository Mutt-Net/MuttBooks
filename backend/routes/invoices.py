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
