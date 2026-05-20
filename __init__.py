from flask import Flask
from config import Config
from models import db, User
from flask_login import LoginManager
from flask_cors import CORS
import os

login_manager = LoginManager()

def create_app(config_class=Config):
    app = Flask(__name__, template_folder='templates', static_folder='static')
    app.config.from_object(config_class)

    CORS(app)
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Регистрация Blueprints
    from routes.main import bp as main_bp
    app.register_blueprint(main_bp)

    from routes.auth import bp as auth_bp
    app.register_blueprint(auth_bp)

    from routes.ships import bp as ships_bp
    app.register_blueprint(ships_bp)

    from routes.ports import bp as ports_bp
    app.register_blueprint(ports_bp)

    from routes.charterers import bp as charterers_bp
    app.register_blueprint(charterers_bp)

    from routes.cargo import bp as cargo_bp
    app.register_blueprint(cargo_bp)

    from routes.crew import bp as crew_bp
    app.register_blueprint(crew_bp)

    from routes.voyages import bp as voyages_bp
    app.register_blueprint(voyages_bp)

    from routes.orders import bp as orders_bp
    app.register_blueprint(orders_bp)

    from routes.tickets import bp as tickets_bp
    app.register_blueprint(tickets_bp)

    from routes.transport_orders import bp as transport_orders_bp
    app.register_blueprint(transport_orders_bp)

    from routes.reports import bp as reports_bp
    app.register_blueprint(reports_bp)

    # Создание таблиц и начальных данных
    with app.app_context():
        if not os.path.exists(app.config['SQLALCHEMY_DATABASE_URI'].replace('sqlite:///', '')):
            db.create_all()
            init_default_data()

    return app


def init_default_data():
    """Создание начальных справочных данных."""
    from models import ShipCategory, VoyageType, Ports, User

    # Категории судов
    categories = [
        ShipCategory(name='Грузовое', description='Только грузовые перевозки'),
        ShipCategory(name='Пассажирское', description='Только пассажирские перевозки'),
        ShipCategory(name='Смешанное', description='Грузовые и пассажирские перевозки'),
    ]
    for c in categories:
        if not ShipCategory.query.filter_by(name=c.name).first():
            db.session.add(c)

    # Типы рейсов
    vtypes = [
        VoyageType(type_name='Грузовой', description='Перевозка грузов'),
        VoyageType(type_name='Пассажирский', description='Перевозка пассажиров'),
        VoyageType(type_name='Смешанный', description='Грузы и пассажиры'),
    ]
    for v in vtypes:
        if not VoyageType.query.filter_by(type_name=v.type_name).first():
            db.session.add(v)

    # Демо-порты
    demo_ports = [
        Ports(name='Порт Санкт-Петербург', country='Россия', coordinates='59.9343° N, 30.3351° E'),
        Ports(name='Порт Новороссийск', country='Россия', coordinates='44.7235° N, 37.7686° E'),
        Ports(name='Порт Владивосток', country='Россия', coordinates='43.1198° N, 131.8869° E'),
        Ports(name='Порт Роттердам', country='Нидерланды', coordinates='51.9244° N, 4.4777° E'),
        Ports(name='Порт Шанхай', country='Китай', coordinates='31.2304° N, 121.4737° E'),
        Ports(name='Порт Сингапур', country='Сингапур', coordinates='1.3521° N, 103.8198° E'),
        Ports(name='Порт Стамбул', country='Турция', coordinates='41.0082° N, 28.9784° E'),
        Ports(name='Порт Одесса', country='Украина', coordinates='46.4825° N, 30.7233° E'),
    ]
    for p in demo_ports:
        if not Ports.query.filter_by(name=p.name).first():
            db.session.add(p)

    # Администратор по умолчанию
    if not User.query.filter_by(username='admin').first():
        admin = User(username='admin', role='admin')
        admin.set_password('admin')
        db.session.add(admin)

    # Демо-пользователь
    if not User.query.filter_by(username='user').first():
        user = User(username='user', role='user')
        user.set_password('user')
        db.session.add(user)

    # Демо-заказчик
    if not User.query.filter_by(username='customer').first():
        customer = User(username='customer', role='customer')
        customer.set_password('customer')
        db.session.add(customer)

    db.session.commit()
