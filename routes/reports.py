from flask import Blueprint, jsonify
from flask_login import login_required
from models import db, DelayReport, Ship, Ports, RouteStops
from utils import json_response

bp = Blueprint('reports', __name__, url_prefix='/api')

@bp.route('/delayreport', methods=['GET'])
@login_required
@json_response
def get_delay_report():
    delays = DelayReport.query.order_by(DelayReport.change_date.desc()).all()
    result = []
    for d in delays:
        result.append({
            'report_id': d.report_id,
            'ship_id': d.ship_id,
            'ship_name': d.ship.name if d.ship else f"Судно ID: {d.ship_id}",
            'port_id': d.port_id,
            'port_name': d.port.name if d.port else None,
            'delay_reason': d.delay_reason,
            'delay_duration': d.delay_duration,
            'report_date': d.change_date.isoformat() if d.change_date else None,
            'stop_id': d.stop_id
        })
    return jsonify(result)

@bp.route('/coordinatesreport', methods=['GET'])
@login_required
@json_response
def get_coordinates_report():
    ships = Ship.query.filter(Ship.coordinates.isnot(None)).order_by(Ship.name).all()
    result = []
    for s in ships:
        result.append({
            'ship_id': s.ship_id,
            'name': s.name,
            'coordinates': s.coordinates,
            'cargo_capacity': s.cargo_capacity,
            'passenger_capacity': s.passenger_capacity,
            'purpose': s.purpose
        })
    return jsonify(result)

@bp.route('/logs/<entity>', methods=['GET'])
@login_required
@json_response
def get_logs(entity):
    from models import ShipChangeLog, VoyageChangeLog, RouteStopsChangeLog, PortsChangeLog, CargoChangeLog, CrewChangeLog, CharterersChangeLog
    model_map = {
        'ships': ShipChangeLog,
        'voyages': VoyageChangeLog,
        'routestops': RouteStopsChangeLog,
        'ports': PortsChangeLog,
        'cargo': CargoChangeLog,
        'crew': CrewChangeLog,
        'charterers': CharterersChangeLog
    }
    model = model_map.get(entity)
    if not model:
        return jsonify({'error': 'Неизвестная сущность'}), 400
    logs = model.query.order_by(model.change_date.desc()).limit(200).all()
    result = []
    for log in logs:
        result.append({
            'log_id': log.log_id,
            'entity_id': getattr(log, list(log.__table__.columns.keys())[1], None),
            'change_date': log.change_date.isoformat() if log.change_date else None,
            'change_type': log.change_type,
            'user_id': log.user_id
        })
    return jsonify(result)
