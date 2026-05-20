from flask import Blueprint, request, jsonify
from flask_login import login_required
from models import db, Orders, Charterers, Cargo, Voyage
from routes.auth import admin_required
from utils import json_response

bp = Blueprint('orders', __name__, url_prefix='/api')

@bp.route('/orders', methods=['GET'])
@login_required
@admin_required
@json_response
def get_orders():
    orders = Orders.query.order_by(Orders.order_date.desc()).all()
    result = []
    for o in orders:
        result.append({
            'order_id': o.order_id,
            'charterer_id': o.charterer_id,
            'charterer_name': o.charterer.name if o.charterer else None,
            'cargo_id': o.cargo_id,
            'cargo_name': o.cargo.name if o.cargo else None,
            'voyage_id': o.voyage_id,
            'order_date': o.order_date.isoformat() if o.order_date else None,
            'total_price': float(o.total_price) if o.total_price else None,
            'status': o.status
        })
    return jsonify(result)

@bp.route('/orders', methods=['POST'])
@login_required
@admin_required
@json_response
def add_order():
    data = request.json
    o = Orders(
        charterer_id=int(data['charterer_id']) if data.get('charterer_id') else None,
        cargo_id=int(data['cargo_id']) if data.get('cargo_id') else None,
        voyage_id=int(data['voyage_id']) if data.get('voyage_id') else None,
        total_price=float(data['total_price']) if data.get('total_price') else None,
        status=data.get('status', 'pending')
    )
    db.session.add(o)
    db.session.commit()
    return jsonify({'message': 'Заказ добавлен'})

@bp.route('/orders/<int:order_id>', methods=['PUT'])
@login_required
@admin_required
@json_response
def update_order(order_id):
    data = request.json
    o = Orders.query.get_or_404(order_id)
    o.charterer_id = int(data['charterer_id']) if data.get('charterer_id') else None
    o.cargo_id = int(data['cargo_id']) if data.get('cargo_id') else None
    o.voyage_id = int(data['voyage_id']) if data.get('voyage_id') else None
    o.total_price = float(data['total_price']) if data.get('total_price') else None
    o.status = data.get('status', o.status)
    db.session.commit()
    return jsonify({'message': 'Заказ обновлен'})

@bp.route('/orders/<int:order_id>', methods=['DELETE'])
@login_required
@admin_required
@json_response
def delete_order(order_id):
    o = Orders.query.get_or_404(order_id)
    db.session.delete(o)
    db.session.commit()
    return jsonify({'message': 'Заказ удален'})
