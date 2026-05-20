from flask import Blueprint, request, jsonify
from flask_login import login_required
from models import db, Crew, Ship
from routes.auth import admin_required
from utils import json_response

bp = Blueprint('crew', __name__, url_prefix='/api')

@bp.route('/crew', methods=['GET'])
@login_required
@json_response
def get_crew():
    crew = Crew.query.all()
    result = []
    for c in crew:
        result.append({
            'crew_id': c.crew_id,
            'first_name': c.first_name,
            'last_name': c.last_name,
            'position': c.position,
            'ship_id': c.ship_id,
            'ship_name': c.ship.name if c.ship else f"Судно ID: {c.ship_id}"
        })
    return jsonify(result)

@bp.route('/crew', methods=['POST'])
@login_required
@admin_required
@json_response
def add_crew():
    data = request.json
    c = Crew(
        first_name=data['first_name'],
        last_name=data['last_name'],
        position=data.get('position'),
        ship_id=int(data['ship_id']) if data.get('ship_id') else None
    )
    db.session.add(c)
    db.session.commit()
    return jsonify({'message': 'Член экипажа успешно добавлен'})

@bp.route('/crew/<int:crew_id>', methods=['PUT'])
@login_required
@admin_required
@json_response
def update_crew(crew_id):
    data = request.json
    c = Crew.query.get_or_404(crew_id)
    c.first_name = data['first_name']
    c.last_name = data['last_name']
    c.position = data.get('position')
    c.ship_id = int(data['ship_id']) if data.get('ship_id') else None
    db.session.commit()
    return jsonify({'message': 'Член экипажа успешно обновлен'})

@bp.route('/crew/<int:crew_id>', methods=['DELETE'])
@login_required
@admin_required
@json_response
def delete_crew(crew_id):
    c = Crew.query.get_or_404(crew_id)
    db.session.delete(c)
    db.session.commit()
    return jsonify({'message': 'Член экипажа успешно удален'})
