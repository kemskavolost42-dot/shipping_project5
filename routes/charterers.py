from flask import Blueprint, request, jsonify
from flask_login import login_required
from models import db, Charterers
from routes.auth import admin_required
from utils import json_response

bp = Blueprint('charterers', __name__, url_prefix='/api')

@bp.route('/charterers', methods=['GET'])
@login_required
@json_response
def get_charterers():
    charterers = Charterers.query.order_by(Charterers.name).all()
    return jsonify([{
        'charterer_id': c.charterer_id,
        'name': c.name,
        'contact_person': c.contact_person,
        'phone': c.phone,
        'email': c.email
    } for c in charterers])

@bp.route('/charterers', methods=['POST'])
@login_required
@admin_required
@json_response
def add_charterer():
    data = request.json
    c = Charterers(
        name=data['name'],
        contact_person=data.get('contact_person'),
        phone=data.get('phone'),
        email=data.get('email')
    )
    db.session.add(c)
    db.session.commit()
    return jsonify({'message': 'Фрахтователь успешно добавлен'})

@bp.route('/charterers/<int:charterer_id>', methods=['PUT'])
@login_required
@admin_required
@json_response
def update_charterer(charterer_id):
    data = request.json
    c = Charterers.query.get_or_404(charterer_id)
    c.name = data['name']
    c.contact_person = data.get('contact_person')
    c.phone = data.get('phone')
    c.email = data.get('email')
    db.session.commit()
    return jsonify({'message': 'Фрахтователь успешно обновлен'})

@bp.route('/charterers/<int:charterer_id>', methods=['DELETE'])
@login_required
@admin_required
@json_response
def delete_charterer(charterer_id):
    c = Charterers.query.get_or_404(charterer_id)
    if c.orders.count() > 0:
        return jsonify({'error': 'Невозможно удалить фрахтователя, есть связанные заказы'}), 400
    if c.voyages.count() > 0:
        return jsonify({'error': 'Невозможно удалить фрахтователя, есть связанные рейсы'}), 400
    db.session.delete(c)
    db.session.commit()
    return jsonify({'message': 'Фрахтователь успешно удален'})
