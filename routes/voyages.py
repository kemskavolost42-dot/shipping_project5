from flask import Blueprint, request, jsonify
from flask_login import login_required
from models import db, Voyage, VoyageType, Ship, Ports, Cargo, Charterers, RouteStops
from routes.auth import admin_required
from utils import parse_datetime, json_response

bp = Blueprint('voyages', __name__, url_prefix='/api')

# --- ТИПЫ РЕЙСОВ ---
@bp.route('/voyagetypes', methods=['GET'])
@login_required
@json_response
def get_voyage_types():
    types = VoyageType.query.order_by(VoyageType.type_name).all()
    return jsonify([{'voyage_type_id': v.voyage_type_id, 'type_name': v.type_name, 'description': v.description} for v in types])

@bp.route('/voyagetypes', methods=['POST'])
@login_required
@admin_required
@json_response
def add_voyage_type():
    data = request.json
    v = VoyageType(type_name=data['type_name'], description=data.get('description'))
    db.session.add(v)
    db.session.commit()
    return jsonify({'message': 'Тип рейса успешно добавлен'})

@bp.route('/voyagetypes/<int:voyage_type_id>', methods=['PUT'])
@login_required
@admin_required
@json_response
def update_voyage_type(voyage_type_id):
    data = request.json
    v = VoyageType.query.get_or_404(voyage_type_id)
    v.type_name = data['type_name']
    v.description = data.get('description')
    db.session.commit()
    return jsonify({'message': 'Тип рейса успешно обновлен'})

@bp.route('/voyagetypes/<int:voyage_type_id>', methods=['DELETE'])
@login_required
@admin_required
@json_response
def delete_voyage_type(voyage_type_id):
    v = VoyageType.query.get_or_404(voyage_type_id)
    if v.voyages.count() > 0:
        return jsonify({'error': 'Невозможно удалить тип рейса, так как он используется'}), 400
    db.session.delete(v)
    db.session.commit()
    return jsonify({'message': 'Тип рейса успешно удален'})

# --- РЕЙСЫ ---
@bp.route('/voyage', methods=['GET'])
@login_required
@json_response
def get_voyages():
    voyages = Voyage.query.order_by(Voyage.voyage_id.desc()).all()
    result = []
    for v in voyages:
        result.append({
            'voyage_id': v.voyage_id,
            'ship_id': v.ship_id,
            'ship_name': v.ship_obj.name if v.ship_obj else f"Судно ID: {v.ship_id}",
            'general_cargo': v.general_cargo,
            'cargo_name': v.cargo_obj.name if v.cargo_obj else None,
            'charterer_id': v.charterer_id,
            'charterer_name': v.charterer_obj.name if v.charterer_obj else None,
            'departure_port_id': v.departure_port_id,
            'departure_port_name': v.departure_port_obj.name if v.departure_port_obj else None,
            'loading_port_id': v.loading_port_id,
            'loading_port_name': v.loading_port_obj.name if v.loading_port_obj else None,
            'arrival_port_id': v.arrival_port_id,
            'arrival_port_name': v.arrival_port_obj.name if v.arrival_port_obj else None,
            'voyage_type_id': v.voyage_type_id,
            'voyage_type_name': v.voyage_type.type_name if v.voyage_type else None,
            'departure_time': v.departure_time.isoformat() if v.departure_time else None,
            'arrival_time': v.arrival_time.isoformat() if v.arrival_time else None,
            'status': v.status
        })
    return jsonify(result)

@bp.route('/voyage', methods=['POST'])
@login_required
@admin_required
@json_response
def add_voyage():
    data = request.json
    v = Voyage(
        ship_id=int(data['ship_id']) if data.get('ship_id') else None,
        general_cargo=int(data['general_cargo']) if data.get('general_cargo') else None,
        charterer_id=int(data['charterer_id']) if data.get('charterer_id') else None,
        departure_port_id=int(data['departure_port_id']) if data.get('departure_port_id') else None,
        loading_port_id=int(data['loading_port_id']) if data.get('loading_port_id') else None,
        arrival_port_id=int(data['arrival_port_id']) if data.get('arrival_port_id') else None,
        voyage_type_id=int(data['voyage_type_id']) if data.get('voyage_type_id') else None,
        departure_time=parse_datetime(data.get('departure_time')),
        arrival_time=parse_datetime(data.get('arrival_time')),
        status=data.get('status', 'planned')
    )
    db.session.add(v)
    db.session.commit()
    return jsonify({'message': 'Рейс успешно добавлен'})

@bp.route('/voyage/<int:voyage_id>', methods=['PUT'])
@login_required
@admin_required
@json_response
def update_voyage(voyage_id):
    data = request.json
    v = Voyage.query.get_or_404(voyage_id)
    v.ship_id = int(data['ship_id']) if data.get('ship_id') else None
    v.general_cargo = int(data['general_cargo']) if data.get('general_cargo') else None
    v.charterer_id = int(data['charterer_id']) if data.get('charterer_id') else None
    v.departure_port_id = int(data['departure_port_id']) if data.get('departure_port_id') else None
    v.loading_port_id = int(data['loading_port_id']) if data.get('loading_port_id') else None
    v.arrival_port_id = int(data['arrival_port_id']) if data.get('arrival_port_id') else None
    v.voyage_type_id = int(data['voyage_type_id']) if data.get('voyage_type_id') else None
    v.departure_time = parse_datetime(data.get('departure_time'))
    v.arrival_time = parse_datetime(data.get('arrival_time'))
    v.status = data.get('status', v.status)
    db.session.commit()
    return jsonify({'message': 'Рейс успешно обновлен'})

@bp.route('/voyage/<int:voyage_id>', methods=['DELETE'])
@login_required
@admin_required
@json_response
def delete_voyage(voyage_id):
    v = Voyage.query.get_or_404(voyage_id)
    db.session.delete(v)
    db.session.commit()
    return jsonify({'message': 'Рейс успешно удален'})

# --- ОСТАНОВКИ ---
@bp.route('/routestops', methods=['GET'])
@login_required
@json_response
def get_route_stops():
    voyage_id = request.args.get('voyage_id')
    if not voyage_id:
        return jsonify({'error': 'Необходимо указать voyage_id'}), 400
    stops = RouteStops.query.filter_by(voyage_id=int(voyage_id)).order_by(RouteStops.stop_order).all()
    result = []
    for s in stops:
        result.append({
            'stop_id': s.stop_id,
            'voyage_id': s.voyage_id,
            'port_id': s.port_id,
            'port_name': s.port.name if s.port else None,
            'planned_departure_time': s.planned_departure_time.isoformat() if s.planned_departure_time else None,
            'actual_departure_time': s.actual_departure_time.isoformat() if s.actual_departure_time else None,
            'planned_arrival_time': s.planned_arrival_time.isoformat() if s.planned_arrival_time else None,
            'actual_arrival_time': s.actual_arrival_time.isoformat() if s.actual_arrival_time else None,
            'delay_reason': s.delay_reason,
            'stop_order': s.stop_order
        })
    return jsonify(result)

@bp.route('/routestops', methods=['POST'])
@login_required
@admin_required
@json_response
def add_route_stop():
    data = request.json
    s = RouteStops(
        voyage_id=int(data['voyage_id']),
        port_id=int(data['port_id']) if data.get('port_id') else None,
        planned_departure_time=parse_datetime(data.get('planned_departure_time')),
        actual_departure_time=parse_datetime(data.get('actual_departure_time')),
        planned_arrival_time=parse_datetime(data.get('planned_arrival_time')),
        actual_arrival_time=parse_datetime(data.get('actual_arrival_time')),
        delay_reason=data.get('delay_reason'),
        stop_order=data.get('stop_order')
    )
    db.session.add(s)
    db.session.commit()
    return jsonify({'message': 'Остановка добавлена', 'stop_id': s.stop_id})

@bp.route('/routestops/<int:stop_id>', methods=['PUT'])
@login_required
@admin_required
@json_response
def update_route_stop(stop_id):
    data = request.json
    s = RouteStops.query.get_or_404(stop_id)
    s.voyage_id = int(data['voyage_id'])
    s.port_id = int(data['port_id']) if data.get('port_id') else None
    s.planned_departure_time = parse_datetime(data.get('planned_departure_time'))
    s.actual_departure_time = parse_datetime(data.get('actual_departure_time'))
    s.planned_arrival_time = parse_datetime(data.get('planned_arrival_time'))
    s.actual_arrival_time = parse_datetime(data.get('actual_arrival_time'))
    s.delay_reason = data.get('delay_reason')
    s.stop_order = data.get('stop_order')
    db.session.commit()
    return jsonify({'message': 'Остановка обновлена'})

@bp.route('/routestops/<int:stop_id>', methods=['DELETE'])
@login_required
@admin_required
@json_response
def delete_route_stop(stop_id):
    s = RouteStops.query.get_or_404(stop_id)
    db.session.delete(s)
    db.session.commit()
    return jsonify({'message': 'Остановка удалена'})
