from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from models import db, Tickets, Voyage, Ports, Ship, VoyageType
from routes.auth import user_or_admin_required
from utils import parse_datetime, json_response

bp = Blueprint('tickets', __name__, url_prefix='/api')

@bp.route('/tickets', methods=['GET'])
@login_required
@user_or_admin_required
@json_response
def get_tickets():
    if current_user.role == 'admin':
        tickets = Tickets.query.order_by(Tickets.purchase_date.desc()).all()
    else:
        tickets = Tickets.query.filter_by(user_id=current_user.user_id).order_by(Tickets.purchase_date.desc()).all()
    result = []
    for t in tickets:
        voyage = Voyage.query.get(t.voyage_id) if t.voyage_id else None
        result.append({
            'ticket_id': t.ticket_id,
            'user_id': t.user_id,
            'voyage_id': t.voyage_id,
            'passenger_name': t.passenger_name,
            'seat_number': t.seat_number,
            'ticket_price': float(t.ticket_price) if t.ticket_price else None,
            'purchase_date': t.purchase_date.isoformat() if t.purchase_date else None,
            'status': t.status,
            'ship_name': voyage.ship_obj.name if voyage and voyage.ship_obj else None,
            'departure_port_name': voyage.departure_port_obj.name if voyage and voyage.departure_port_obj else None,
            'arrival_port_name': voyage.arrival_port_obj.name if voyage and voyage.arrival_port_obj else None,
            'departure_time': voyage.departure_time.isoformat() if voyage and voyage.departure_time else None,
            'arrival_time': voyage.arrival_time.isoformat() if voyage and voyage.arrival_time else None
        })
    return jsonify(result)

@bp.route('/tickets', methods=['POST'])
@login_required
@user_or_admin_required
@json_response
def add_ticket():
    data = request.json
    voyage = Voyage.query.get(int(data['voyage_id'])) if data.get('voyage_id') else None
    if not voyage:
        return jsonify({'error': 'Рейс не найден'}), 400
    vt = VoyageType.query.get(voyage.voyage_type_id)
    if vt and vt.type_name == 'Грузовой':
        return jsonify({'error': 'На грузовой рейс нельзя купить билет'}), 400

    t = Tickets(
        user_id=current_user.user_id,
        voyage_id=int(data['voyage_id']),
        passenger_name=data.get('passenger_name', current_user.username),
        seat_number=data.get('seat_number'),
        ticket_price=float(data['ticket_price']) if data.get('ticket_price') else 0,
        status='active'
    )
    db.session.add(t)
    db.session.commit()
    return jsonify({'message': 'Билет успешно куплен!'})

@bp.route('/tickets/<int:ticket_id>', methods=['PUT'])
@login_required
@user_or_admin_required
@json_response
def update_ticket(ticket_id):
    data = request.json
    t = Tickets.query.get_or_404(ticket_id)
    if current_user.role != 'admin' and t.user_id != current_user.user_id:
        return jsonify({'error': 'Доступ запрещен'}), 403
    t.status = data.get('status', t.status)
    db.session.commit()
    return jsonify({'message': 'Билет обновлен'})

@bp.route('/tickets/<int:ticket_id>', methods=['DELETE'])
@login_required
@user_or_admin_required
@json_response
def delete_ticket(ticket_id):
    t = Tickets.query.get_or_404(ticket_id)
    if current_user.role != 'admin' and t.user_id != current_user.user_id:
        return jsonify({'error': 'Доступ запрещен'}), 403
    db.session.delete(t)
    db.session.commit()
    return jsonify({'message': 'Билет удален'})

@bp.route('/passenger_voyages', methods=['GET'])
@login_required
@user_or_admin_required
@json_response
def get_passenger_voyages():
    """Пассажирские и смешанные рейсы для покупки билетов."""
    vtypes = VoyageType.query.filter(VoyageType.type_name.in_(['Пассажирский', 'Смешанный'])).all()
    vt_ids = [v.voyage_type_id for v in vtypes]
    voyages = Voyage.query.filter(Voyage.voyage_type_id.in_(vt_ids), Voyage.status.in_(['planned', 'active'])).order_by(Voyage.departure_time).all()
    result = []
    for v in voyages:
        result.append({
            'voyage_id': v.voyage_id,
            'ship_id': v.ship_id,
            'ship_name': v.ship_obj.name if v.ship_obj else None,
            'passenger_capacity': v.ship_obj.passenger_capacity if v.ship_obj else 0,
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
