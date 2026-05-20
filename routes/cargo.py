from flask import Blueprint, request, jsonify
from flask_login import login_required
from models import db, Cargo, CargoType
from routes.auth import admin_required
from utils import json_response

bp = Blueprint('cargo', __name__, url_prefix='/api')

# --- ТИПЫ ГРУЗОВ ---
@bp.route('/cargotypes', methods=['GET'])
@login_required
@json_response
def get_cargo_types():
    types = CargoType.query.order_by(CargoType.type_name).all()
    return jsonify([{'type_id': t.type_id, 'type_name': t.type_name, 'description': t.description} for t in types])

@bp.route('/cargotypes', methods=['POST'])
@login_required
@admin_required
@json_response
def add_cargo_type():
    data = request.json
    t = CargoType(type_name=data['type_name'], description=data.get('description'))
    db.session.add(t)
    db.session.commit()
    return jsonify({'message': 'Тип груза успешно добавлен'})

@bp.route('/cargotypes/<int:type_id>', methods=['PUT'])
@login_required
@admin_required
@json_response
def update_cargo_type(type_id):
    data = request.json
    t = CargoType.query.get_or_404(type_id)
    t.type_name = data['type_name']
    t.description = data.get('description')
    db.session.commit()
    return jsonify({'message': 'Тип груза успешно обновлен'})

@bp.route('/cargotypes/<int:type_id>', methods=['DELETE'])
@login_required
@admin_required
@json_response
def delete_cargo_type(type_id):
    t = CargoType.query.get_or_404(type_id)
    if t.cargos.count() > 0:
        return jsonify({'error': 'Невозможно удалить тип груза, так как он используется'}), 400
    db.session.delete(t)
    db.session.commit()
    return jsonify({'message': 'Тип груза успешно удален'})

# --- ГРУЗЫ ---
@bp.route('/cargo', methods=['GET'])
@login_required
@json_response
def get_cargo():
    cargo = Cargo.query.all()
    result = []
    for c in cargo:
        result.append({
            'cargo_id': c.cargo_id,
            'name': c.name,
            'weight': float(c.weight) if c.weight else None,
            'type_id': c.type_id,
            'type_name': c.cargo_type.type_name if c.cargo_type else f"Тип ID: {c.type_id}",
            'description': c.description,
            'price': float(c.price) if c.price else None
        })
    return jsonify(result)

@bp.route('/cargo_simple', methods=['GET'])
@login_required
@json_response
def get_cargo_simple():
    cargo = Cargo.query.order_by(Cargo.name).all()
    return jsonify([{'cargo_id': c.cargo_id, 'name': c.name} for c in cargo])

@bp.route('/cargo', methods=['POST'])
@login_required
@admin_required
@json_response
def add_cargo():
    data = request.json
    c = Cargo(
        name=data['name'],
        weight=float(data['weight']) if data.get('weight') else None,
        type_id=int(data['type_id']) if data.get('type_id') else None,
        description=data.get('description'),
        price=float(data['price']) if data.get('price') else None
    )
    db.session.add(c)
    db.session.commit()
    return jsonify({'message': 'Груз успешно добавлен'})

@bp.route('/cargo/<int:cargo_id>', methods=['PUT'])
@login_required
@admin_required
@json_response
def update_cargo(cargo_id):
    data = request.json
    c = Cargo.query.get_or_404(cargo_id)
    c.name = data['name']
    c.weight = float(data['weight']) if data.get('weight') else None
    c.type_id = int(data['type_id']) if data.get('type_id') else None
    c.description = data.get('description')
    c.price = float(data['price']) if data.get('price') else None
    db.session.commit()
    return jsonify({'message': 'Груз успешно обновлен'})

@bp.route('/cargo/<int:cargo_id>', methods=['DELETE'])
@login_required
@admin_required
@json_response
def delete_cargo(cargo_id):
    c = Cargo.query.get_or_404(cargo_id)
    db.session.delete(c)
    db.session.commit()
    return jsonify({'message': 'Груз успешно удален'})
