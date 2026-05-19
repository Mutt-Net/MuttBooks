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
