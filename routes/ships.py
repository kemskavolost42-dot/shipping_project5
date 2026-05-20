from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from models import db, Ship, Ports, ShipCategory
from routes.auth import admin_required
from utils import json_response, parse_date

bp = Blueprint('ships', __name__, url_prefix='/api')

@bp.route('/ships', methods=['GET'])
@login_required
@json_response
def get_ships():
    ships = Ship.query.all()
    result = []
    for s in ships:
        result.append({
            'ship_id': s.ship_id,
            'name': s.name,
            'cargo_capacity': s.cargo_capacity,
            'passenger_capacity': s.passenger_capacity or 0,
            'home_port': s.home_port,
            'home_port_name': s.home_port_obj.name if s.home_port_obj else f"Порт ID: {s.home_port}",
            'purpose': s.purpose,
            'coordinates': s.coordinates,
            'repair_date': str(s.repair_date) if s.repair_date else None,
            'category_id': s.category_id,
            'category_name': s.category.name if s.category else f"Категория ID: {s.category_id}"
        })
    return jsonify(result)

@bp.route('/ships_simple', methods=['GET'])
@login_required
@json_response
def get_ships_simple():
    ships = Ship.query.order_by(Ship.name).all()
    return jsonify([{'ship_id': s.ship_id, 'name': s.name} for s in ships])

@bp.route('/ships', methods=['POST'])
@login_required
@admin_required
@json_response
def add_ship():
    data = request.json
    ship = Ship(
        name=data['name'],
        cargo_capacity=int(data.get('cargo_capacity', 0) or 0),
        passenger_capacity=int(data.get('passenger_capacity', 0) or 0),
        home_port=int(data['home_port']) if data.get('home_port') else None,
        purpose=data.get('purpose'),
        coordinates=data.get('coordinates'),
        repair_date=parse_date(data.get('repair_date')),
        category_id=int(data['category_id']) if data.get('category_id') else None
    )
    db.session.add(ship)
    db.session.commit()
    return jsonify({'message': 'Судно успешно добавлено'})

@bp.route('/ships/<int:ship_id>', methods=['PUT'])
@login_required
@admin_required
@json_response
def update_ship(ship_id):
    data = request.json
    ship = Ship.query.get_or_404(ship_id)
    ship.name = data['name']
    ship.cargo_capacity = int(data.get('cargo_capacity', 0) or 0)
    ship.passenger_capacity = int(data.get('passenger_capacity', 0) or 0)
    ship.home_port = int(data['home_port']) if data.get('home_port') else None
    ship.purpose = data.get('purpose')
    ship.coordinates = data.get('coordinates')
    ship.repair_date = parse_date(data.get('repair_date'))
    ship.category_id = int(data['category_id']) if data.get('category_id') else None
    db.session.commit()
    return jsonify({'message': 'Судно успешно обновлено'})

@bp.route('/ships/<int:ship_id>', methods=['DELETE'])
@login_required
@admin_required
@json_response
def delete_ship(ship_id):
    ship = Ship.query.get_or_404(ship_id)
    if ship.crew.count() > 0:
        return jsonify({'error': 'Невозможно удалить судно, так как оно используется в таблице экипажей'}), 400
    if ship.voyages.count() > 0:
        return jsonify({'error': 'Невозможно удалить судно, так как оно используется в таблице рейсов'}), 400
    db.session.delete(ship)
    db.session.commit()
    return jsonify({'message': 'Судно успешно удалено'})

@bp.route('/shipcategories', methods=['GET'])
@login_required
@json_response
def get_ship_categories():
    cats = ShipCategory.query.order_by(ShipCategory.name).all()
    return jsonify([{'category_id': c.category_id, 'name': c.name, 'description': c.description} for c in cats])

@bp.route('/shipcategories', methods=['POST'])
@login_required
@admin_required
@json_response
def add_ship_category():
    data = request.json
    cat = ShipCategory(name=data['name'], description=data.get('description'))
    db.session.add(cat)
    db.session.commit()
    return jsonify({'message': 'Категория судна успешно добавлена'})

@bp.route('/shipcategories/<int:category_id>', methods=['PUT'])
@login_required
@admin_required
@json_response
def update_ship_category(category_id):
    data = request.json
    cat = ShipCategory.query.get_or_404(category_id)
    cat.name = data['name']
    cat.description = data.get('description')
    db.session.commit()
    return jsonify({'message': 'Категория судна успешно обновлена'})

@bp.route('/shipcategories/<int:category_id>', methods=['DELETE'])
@login_required
@admin_required
@json_response
def delete_ship_category(category_id):
    cat = ShipCategory.query.get_or_404(category_id)
    if cat.ships.count() > 0:
        return jsonify({'error': 'Невозможно удалить категорию, так как она используется'}), 400
    db.session.delete(cat)
    db.session.commit()
    return jsonify({'message': 'Категория судна успешно удалена'})
