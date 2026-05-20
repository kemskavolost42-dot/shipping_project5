from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from models import db, TransportOrders, Voyage, Ports, Ship, VoyageType
from routes.auth import customer_required
from utils import parse_datetime, json_response

bp = Blueprint('transport_orders', __name__, url_prefix='/api')

@bp.route('/transportorders', methods=['GET'])
@login_required
@customer_required
@json_response
def get_transport_orders():
    if current_user.role == 'admin':
        orders = TransportOrders.query.order_by(TransportOrders.order_date.desc()).all()
    else:
        orders = TransportOrders.query.filter_by(user_id=current_user.user_id).order_by(TransportOrders.order_date.desc()).all()
    result = []
    for o in orders:
        voyage = Voyage.query.get(o.voyage_id) if o.voyage_id else None
        result.append({
            'transport_order_id': o.transport_order_id,
            'user_id': o.user_id,
            'voyage_id': o.voyage_id,
            'cargo_description': o.cargo_description,
            'cargo_weight': float(o.cargo_weight) if o.cargo_weight else None,
            'from_port_id': o.from_port_id,
            'from_port_name': o.from_port.name if o.from_port else None,
            'to_port_id': o.to_port_id,
            'to_port_name': o.to_port.name if o.to_port else None,
            'order_date': o.order_date.isoformat() if o.order_date else None,
            'total_price': float(o.total_price) if o.total_price else None,
            'status': o.status,
            'ship_name': voyage.ship_obj.name if voyage and voyage.ship_obj else None,
            'departure_time': voyage.departure_time.isoformat() if voyage and voyage.departure_time else None,
            'arrival_time': voyage.arrival_time.isoformat() if voyage and voyage.arrival_time else None
        })
    return jsonify(result)

@bp.route('/transportorders', methods=['POST'])
@login_required
@customer_required
@json_response
def add_transport_order():
    data = request.json
    o = TransportOrders(
        user_id=current_user.user_id,
        voyage_id=int(data['voyage_id']),
        cargo_description=data.get('cargo_description'),
        cargo_weight=float(data['cargo_weight']) if data.get('cargo_weight') else None,
        from_port_id=int(data['from_port_id']) if data.get('from_port_id') else None,
        to_port_id=int(data['to_port_id']) if data.get('to_port_id') else None,
        total_price=float(data['total_price']) if data.get('total_price') else None,
        status='pending'
    )
    db.session.add(o)
    db.session.commit()
    return jsonify({'message': 'Транспортный заказ успешно создан!'})

@bp.route('/transportorders/<int:order_id>', methods=['PUT'])
@login_required
@customer_required
@json_response
def update_transport_order(order_id):
    data = request.json
    o = TransportOrders.query.get_or_404(order_id)
    if current_user.role != 'admin' and o.user_id != current_user.user_id:
        return jsonify({'error': 'Доступ запрещен'}), 403
    o.voyage_id = int(data['voyage_id'])
    o.cargo_description = data.get('cargo_description')
    o.cargo_weight = float(data['cargo_weight']) if data.get('cargo_weight') else None
    o.from_port_id = int(data['from_port_id']) if data.get('from_port_id') else None
    o.to_port_id = int(data['to_port_id']) if data.get('to_port_id') else None
    o.total_price = float(data['total_price']) if data.get('total_price') else None
    o.status = data.get('status', o.status)
    db.session.commit()
    return jsonify({'message': 'Транспортный заказ обновлен'})

@bp.route('/transportorders/<int:order_id>', methods=['DELETE'])
@login_required
@customer_required
@json_response
def delete_transport_order(order_id):
    o = TransportOrders.query.get_or_404(order_id)
    if current_user.role != 'admin' and o.user_id != current_user.user_id:
        return jsonify({'error': 'Доступ запрещен'}), 403
    db.session.delete(o)
    db.session.commit()
    return jsonify({'message': 'Транспортный заказ удален'})

@bp.route('/cargo_voyages', methods=['GET'])
@login_required
@customer_required
@json_response
def get_cargo_voyages():
    """Грузовые и смешанные рейсы для заказчиков."""
    vtypes = VoyageType.query.filter(VoyageType.type_name.in_(['Грузовой', 'Смешанный'])).all()
    vt_ids = [v.voyage_type_id for v in vtypes]
    voyages = Voyage.query.filter(Voyage.voyage_type_id.in_(vt_ids), Voyage.status.in_(['planned', 'active'])).order_by(Voyage.departure_time).all()
    result = []
    for v in voyages:
        result.append({
            'voyage_id': v.voyage_id,
            'ship_id': v.ship_id,
            'ship_name': v.ship_obj.name if v.ship_obj else None,
            'cargo_capacity': v.ship_obj.cargo_capacity if v.ship_obj else 0,
            'departure_port_id': v.departure_port_id,
            'arrival_port_id': v.arrival_port_id,
            'loading_port_id': v.loading_port_id,
            'departure_time': v.departure_time.isoformat() if v.departure_time else None,
            'arrival_time': v.arrival_time.isoformat() if v.arrival_time else None,
            'status': v.status,
            'departure_port_name': v.departure_port_obj.name if v.departure_port_obj else None,
            'arrival_port_name': v.arrival_port_obj.name if v.arrival_port_obj else None,
            'loading_port_name': v.loading_port_obj.name if v.loading_port_obj else None,
            'voyage_type_name': v.voyage_type.type_name if v.voyage_type else None
        })
    return jsonify(result)
