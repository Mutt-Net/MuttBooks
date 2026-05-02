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
