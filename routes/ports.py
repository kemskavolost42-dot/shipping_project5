from flask import Blueprint, request, jsonify
from flask_login import login_required
from models import db, Ports, RouteStops, Ship
from routes.auth import admin_required
from utils import json_response

bp = Blueprint('ports', __name__, url_prefix='/api')

@bp.route('/ports', methods=['GET'])
@login_required
@json_response
def get_ports():
    ports = Ports.query.order_by(Ports.name).all()
    return jsonify([{
        'port_id': p.port_id,
        'name': p.name,
        'country': p.country,
        'coordinates': p.coordinates
    } for p in ports])

@bp.route('/ports', methods=['POST'])
@login_required
@admin_required
@json_response
def add_port():
    data = request.json
    port = Ports(name=data['name'], country=data.get('country'), coordinates=data.get('coordinates'))
    db.session.add(port)
    db.session.commit()
    return jsonify({'message': 'Порт успешно добавлен'})

@bp.route('/ports/<int:port_id>', methods=['PUT'])
@login_required
@admin_required
@json_response
def update_port(port_id):
    data = request.json
    port = Ports.query.get_or_404(port_id)
    port.name = data['name']
    port.country = data.get('country')
    port.coordinates = data.get('coordinates')
    db.session.commit()
    return jsonify({'message': 'Порт успешно обновлен'})

@bp.route('/ports/<int:port_id>', methods=['DELETE'])
@login_required
@admin_required
@json_response
def delete_port(port_id):
    port = Ports.query.get_or_404(port_id)
    if RouteStops.query.filter_by(port_id=port_id).count() > 0:
        return jsonify({'error': 'Невозможно удалить порт, так как он используется в остановках'}), 400
    if Ship.query.filter_by(home_port=port_id).count() > 0:
        return jsonify({'error': 'Невозможно удалить порт, так как он используется как порт базирования'}), 400
    db.session.delete(port)
    db.session.commit()
    return jsonify({'message': 'Порт успешно удален'})
