from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from datetime import datetime

import logging
logger = logging.getLogger(__name__)

db = SQLAlchemy()

# ============================================================
# СПРАВОЧНИКИ
# ============================================================

class ShipCategory(db.Model):
    __tablename__ = 'ship_categories'
    category_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    description = db.Column(db.String(255))

    ships = db.relationship('Ship', backref='category', lazy='dynamic')


class VoyageType(db.Model):
    __tablename__ = 'voyage_types'
    voyage_type_id = db.Column(db.Integer, primary_key=True)
    type_name = db.Column(db.String(255), nullable=False)
    description = db.Column(db.String(255))

    voyages = db.relationship('Voyage', backref='voyage_type', lazy='dynamic')


class Ports(db.Model):
    __tablename__ = 'ports'
    port_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    country = db.Column(db.String(255))
    coordinates = db.Column(db.String(255))

    home_ships = db.relationship('Ship', foreign_keys='Ship.home_port', backref='home_port_obj', lazy='dynamic')
    loading_voyages = db.relationship('Voyage', foreign_keys='Voyage.loading_port_id', backref='loading_port_obj', lazy='dynamic')
    departure_voyages = db.relationship('Voyage', foreign_keys='Voyage.departure_port_id', backref='departure_port_obj', lazy='dynamic')
    arrival_voyages = db.relationship('Voyage', foreign_keys='Voyage.arrival_port_id', backref='arrival_port_obj', lazy='dynamic')
    route_stops = db.relationship('RouteStops', backref='port', lazy='dynamic')


class Charterers(db.Model):
    __tablename__ = 'charterers'
    charterer_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    contact_person = db.Column(db.String(255))
    phone = db.Column(db.String(50))
    email = db.Column(db.String(255))

    orders = db.relationship('Orders', backref='charterer', lazy='dynamic')
    voyages = db.relationship('Voyage', backref='charterer_obj', lazy='dynamic')


class CargoType(db.Model):
    __tablename__ = 'cargo_types'
    type_id = db.Column(db.Integer, primary_key=True)
    type_name = db.Column(db.String(255), nullable=False)
    description = db.Column(db.String(255))

    cargos = db.relationship('Cargo', backref='cargo_type', lazy='dynamic')


# ============================================================
# ОСНОВНЫЕ СУЩНОСТИ
# ============================================================

class Cargo(db.Model):
    __tablename__ = 'cargo'
    cargo_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    weight = db.Column(db.Numeric(10, 2))
    type_id = db.Column(db.Integer, db.ForeignKey('cargo_types.type_id'))
    description = db.Column(db.String(255))
    price = db.Column(db.Numeric(10, 2))

    orders = db.relationship('Orders', backref='cargo', lazy='dynamic')


class Ship(db.Model):
    __tablename__ = 'ships'
    ship_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    cargo_capacity = db.Column(db.Integer)
    passenger_capacity = db.Column(db.Integer, default=0)
    home_port = db.Column(db.Integer, db.ForeignKey('ports.port_id'))
    purpose = db.Column(db.String(255))
    coordinates = db.Column(db.String(255))
    repair_date = db.Column(db.Date)
    category_id = db.Column(db.Integer, db.ForeignKey('ship_categories.category_id'))

    crew = db.relationship('Crew', backref='ship', lazy='dynamic', cascade='all, delete-orphan')
    voyages = db.relationship('Voyage', backref='ship_obj', lazy='dynamic')


class Crew(db.Model):
    __tablename__ = 'crew'
    crew_id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(255), nullable=False)
    last_name = db.Column(db.String(255), nullable=False)
    position = db.Column(db.String(255))
    ship_id = db.Column(db.Integer, db.ForeignKey('ships.ship_id'))


class Voyage(db.Model):
    __tablename__ = 'voyages'
    voyage_id = db.Column(db.Integer, primary_key=True)
    ship_id = db.Column(db.Integer, db.ForeignKey('ships.ship_id'))
    general_cargo = db.Column(db.Integer, db.ForeignKey('cargo.cargo_id'))
    charterer_id = db.Column(db.Integer, db.ForeignKey('charterers.charterer_id'))
    departure_port_id = db.Column(db.Integer, db.ForeignKey('ports.port_id'))
    loading_port_id = db.Column(db.Integer, db.ForeignKey('ports.port_id'))
    arrival_port_id = db.Column(db.Integer, db.ForeignKey('ports.port_id'))
    voyage_type_id = db.Column(db.Integer, db.ForeignKey('voyage_types.voyage_type_id'))
    departure_time = db.Column(db.DateTime)
    arrival_time = db.Column(db.DateTime)
    status = db.Column(db.String(50), default='planned')

    route_stops = db.relationship('RouteStops', backref='voyage', lazy='dynamic', cascade='all, delete-orphan')
    orders = db.relationship('Orders', backref='voyage', lazy='dynamic')
    tickets = db.relationship('Tickets', backref='voyage', lazy='dynamic')
    transport_orders = db.relationship('TransportOrders', backref='voyage', lazy='dynamic')

    cargo_obj = db.relationship('Cargo', foreign_keys=[general_cargo])


class RouteStops(db.Model):
    __tablename__ = 'route_stops'
    stop_id = db.Column(db.Integer, primary_key=True)
    voyage_id = db.Column(db.Integer, db.ForeignKey('voyages.voyage_id'))
    port_id = db.Column(db.Integer, db.ForeignKey('ports.port_id'))
    planned_departure_time = db.Column(db.DateTime)
    actual_departure_time = db.Column(db.DateTime)
    planned_arrival_time = db.Column(db.DateTime)
    actual_arrival_time = db.Column(db.DateTime)
    delay_reason = db.Column(db.String(255))
    stop_order = db.Column(db.Integer)


class DelayReport(db.Model):
    __tablename__ = 'delay_reports'
    report_id = db.Column(db.Integer, primary_key=True)
    ship_id = db.Column(db.Integer, db.ForeignKey('ships.ship_id'))
    port_id = db.Column(db.Integer, db.ForeignKey('ports.port_id'))
    delay_reason = db.Column(db.String(255))
    delay_duration = db.Column(db.Integer)
    change_date = db.Column(db.DateTime, default=datetime.utcnow)
    change_type = db.Column(db.String(50))
    user_id = db.Column(db.Integer)
    stop_id = db.Column(db.Integer, db.ForeignKey('route_stops.stop_id', ondelete='CASCADE'))

    ship = db.relationship('Ship', backref='delay_reports')
    port = db.relationship('Ports', backref='delay_reports')
    stop = db.relationship('RouteStops', backref='delay_report', passive_deletes=True)


# ============================================================
# ЗАКАЗЫ И БИЛЕТЫ
# ============================================================

class Orders(db.Model):
    __tablename__ = 'orders'
    order_id = db.Column(db.Integer, primary_key=True)
    charterer_id = db.Column(db.Integer, db.ForeignKey('charterers.charterer_id'))
    cargo_id = db.Column(db.Integer, db.ForeignKey('cargo.cargo_id'))
    voyage_id = db.Column(db.Integer, db.ForeignKey('voyages.voyage_id'))
    order_date = db.Column(db.DateTime, default=datetime.utcnow)
    total_price = db.Column(db.Numeric(10, 2))
    status = db.Column(db.String(50), default='pending')


class TransportOrders(db.Model):
    __tablename__ = 'transport_orders'
    transport_order_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'))
    voyage_id = db.Column(db.Integer, db.ForeignKey('voyages.voyage_id'))
    cargo_description = db.Column(db.Text)
    cargo_weight = db.Column(db.Numeric(10, 2))
    from_port_id = db.Column(db.Integer, db.ForeignKey('ports.port_id'))
    to_port_id = db.Column(db.Integer, db.ForeignKey('ports.port_id'))
    order_date = db.Column(db.DateTime, default=datetime.utcnow)
    total_price = db.Column(db.Numeric(10, 2))
    status = db.Column(db.String(50), default='pending')

    user = db.relationship('User', backref='transport_orders')
    from_port = db.relationship('Ports', foreign_keys=[from_port_id])
    to_port = db.relationship('Ports', foreign_keys=[to_port_id])


class Tickets(db.Model):
    __tablename__ = 'tickets'
    ticket_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'))
    voyage_id = db.Column(db.Integer, db.ForeignKey('voyages.voyage_id'))
    passenger_name = db.Column(db.String(255), nullable=False)
    seat_number = db.Column(db.String(50))
    ticket_price = db.Column(db.Numeric(10, 2), nullable=False)
    purchase_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(50), default='active')

    user = db.relationship('User', backref='tickets')


# ============================================================
# ПОЛЬЗОВАТЕЛИ
# ============================================================

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    user_id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(255), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default='user')

    def get_id(self):
        return str(self.user_id)

    def set_password(self, password):
        self.password = generate_password_hash(password, method='pbkdf2:sha256')

    def check_password(self, password):
        return check_password_hash(self.password, password)


# ============================================================
# ЛОГИ ИЗМЕНЕНИЙ
# ============================================================

class ShipChangeLog(db.Model):
    __tablename__ = 'ship_change_log'
    log_id = db.Column(db.Integer, primary_key=True)
    ship_id = db.Column(db.Integer)
    change_date = db.Column(db.DateTime, default=datetime.utcnow)
    change_type = db.Column(db.String(10))
    user_id = db.Column(db.Integer)


class VoyageChangeLog(db.Model):
    __tablename__ = 'voyage_change_log'
    log_id = db.Column(db.Integer, primary_key=True)
    voyage_id = db.Column(db.Integer)
    change_date = db.Column(db.DateTime, default=datetime.utcnow)
    change_type = db.Column(db.String(10))
    user_id = db.Column(db.Integer)


class RouteStopsChangeLog(db.Model):
    __tablename__ = 'route_stops_change_log'
    log_id = db.Column(db.Integer, primary_key=True)
    stop_id = db.Column(db.Integer)
    change_date = db.Column(db.DateTime, default=datetime.utcnow)
    change_type = db.Column(db.String(10))
    user_id = db.Column(db.Integer)


class PortsChangeLog(db.Model):
    __tablename__ = 'ports_change_log'
    log_id = db.Column(db.Integer, primary_key=True)
    port_id = db.Column(db.Integer)
    change_date = db.Column(db.DateTime, default=datetime.utcnow)
    change_type = db.Column(db.String(10))
    user_id = db.Column(db.Integer)


class CargoChangeLog(db.Model):
    __tablename__ = 'cargo_change_log'
    log_id = db.Column(db.Integer, primary_key=True)
    cargo_id = db.Column(db.Integer)
    change_date = db.Column(db.DateTime, default=datetime.utcnow)
    change_type = db.Column(db.String(10))
    user_id = db.Column(db.Integer)


class CrewChangeLog(db.Model):
    __tablename__ = 'crew_change_log'
    log_id = db.Column(db.Integer, primary_key=True)
    crew_id = db.Column(db.Integer)
    change_date = db.Column(db.DateTime, default=datetime.utcnow)
    change_type = db.Column(db.String(10))
    user_id = db.Column(db.Integer)


class CharterersChangeLog(db.Model):
    __tablename__ = 'charterers_change_log'
    log_id = db.Column(db.Integer, primary_key=True)
    charterer_id = db.Column(db.Integer)
    change_date = db.Column(db.DateTime, default=datetime.utcnow)
    change_type = db.Column(db.String(10))
    user_id = db.Column(db.Integer)


# ============================================================
# EVENT LISTENERS (триггеры на Python вместо PostgreSQL)
# ============================================================
from sqlalchemy import event

def calculate_delay_duration(planned_departure, actual_departure, planned_arrival, actual_arrival):
    """Рассчитывает задержку в минутах."""
    delay = 0
    if planned_arrival and actual_arrival and actual_arrival > planned_arrival:
        delay = int((actual_arrival - planned_arrival).total_seconds() / 60)
    elif planned_departure and actual_departure and actual_departure > planned_departure:
        delay = int((actual_departure - planned_departure).total_seconds() / 60)
    return delay


# --- Логирование Ship ---
@event.listens_for(Ship, 'after_insert')
def log_ship_insert(mapper, connection, target):
    try:
        from flask_login import current_user
        uid = current_user.user_id if current_user.is_authenticated else None
    except Exception:
        uid = None
    connection.execute(
        db.insert(ShipChangeLog).values(ship_id=target.ship_id, change_type='INSERT', user_id=uid)
    )

@event.listens_for(Ship, 'after_update')
def log_ship_update(mapper, connection, target):
    try:
        from flask_login import current_user
        uid = current_user.user_id if current_user.is_authenticated else None
    except Exception:
        uid = None
    connection.execute(
        db.insert(ShipChangeLog).values(ship_id=target.ship_id, change_type='UPDATE', user_id=uid)
    )

@event.listens_for(Ship, 'after_delete')
def log_ship_delete(mapper, connection, target):
    try:
        from flask_login import current_user
        uid = current_user.user_id if current_user.is_authenticated else None
    except Exception:
        uid = None
    connection.execute(
        db.insert(ShipChangeLog).values(ship_id=target.ship_id, change_type='DELETE', user_id=uid)
    )


# --- Логирование Voyage ---
@event.listens_for(Voyage, 'after_insert')
def log_voyage_insert(mapper, connection, target):
    try:
        from flask_login import current_user
        uid = current_user.user_id if current_user.is_authenticated else None
    except Exception:
        uid = None
    connection.execute(
        db.insert(VoyageChangeLog).values(voyage_id=target.voyage_id, change_type='INSERT', user_id=uid)
    )

@event.listens_for(Voyage, 'after_update')
def log_voyage_update(mapper, connection, target):
    try:
        from flask_login import current_user
        uid = current_user.user_id if current_user.is_authenticated else None
    except Exception:
        uid = None
    connection.execute(
        db.insert(VoyageChangeLog).values(voyage_id=target.voyage_id, change_type='UPDATE', user_id=uid)
    )

@event.listens_for(Voyage, 'after_delete')
def log_voyage_delete(mapper, connection, target):
    try:
        from flask_login import current_user
        uid = current_user.user_id if current_user.is_authenticated else None
    except Exception:
        uid = None
    connection.execute(
        db.insert(VoyageChangeLog).values(voyage_id=target.voyage_id, change_type='DELETE', user_id=uid)
    )


# --- Логирование Ports ---
@event.listens_for(Ports, 'after_insert')
def log_ports_insert(mapper, connection, target):
    try:
        from flask_login import current_user
        uid = current_user.user_id if current_user.is_authenticated else None
    except Exception:
        uid = None
    connection.execute(
        db.insert(PortsChangeLog).values(port_id=target.port_id, change_type='INSERT', user_id=uid)
    )

@event.listens_for(Ports, 'after_update')
def log_ports_update(mapper, connection, target):
    try:
        from flask_login import current_user
        uid = current_user.user_id if current_user.is_authenticated else None
    except Exception:
        uid = None
    connection.execute(
        db.insert(PortsChangeLog).values(port_id=target.port_id, change_type='UPDATE', user_id=uid)
    )


# --- Логирование Cargo ---
@event.listens_for(Cargo, 'after_insert')
def log_cargo_insert(mapper, connection, target):
    try:
        from flask_login import current_user
        uid = current_user.user_id if current_user.is_authenticated else None
    except Exception:
        uid = None
    connection.execute(
        db.insert(CargoChangeLog).values(cargo_id=target.cargo_id, change_type='INSERT', user_id=uid)
    )

@event.listens_for(Cargo, 'after_update')
def log_cargo_update(mapper, connection, target):
    try:
        from flask_login import current_user
        uid = current_user.user_id if current_user.is_authenticated else None
    except Exception:
        uid = None
    connection.execute(
        db.insert(CargoChangeLog).values(cargo_id=target.cargo_id, change_type='UPDATE', user_id=uid)
    )


# --- Логирование Crew ---
@event.listens_for(Crew, 'after_insert')
def log_crew_insert(mapper, connection, target):
    try:
        from flask_login import current_user
        uid = current_user.user_id if current_user.is_authenticated else None
    except Exception:
        uid = None
    connection.execute(
        db.insert(CrewChangeLog).values(crew_id=target.crew_id, change_type='INSERT', user_id=uid)
    )

@event.listens_for(Crew, 'after_update')
def log_crew_update(mapper, connection, target):
    try:
        from flask_login import current_user
        uid = current_user.user_id if current_user.is_authenticated else None
    except Exception:
        uid = None
    connection.execute(
        db.insert(CrewChangeLog).values(crew_id=target.crew_id, change_type='UPDATE', user_id=uid)
    )

@event.listens_for(Crew, 'after_delete')
def log_crew_delete(mapper, connection, target):
    try:
        from flask_login import current_user
        uid = current_user.user_id if current_user.is_authenticated else None
    except Exception:
        uid = None
    connection.execute(
        db.insert(CrewChangeLog).values(crew_id=target.crew_id, change_type='DELETE', user_id=uid)
    )


# --- Логирование Charterers ---
@event.listens_for(Charterers, 'after_insert')
def log_charterers_insert(mapper, connection, target):
    try:
        from flask_login import current_user
        uid = current_user.user_id if current_user.is_authenticated else None
    except Exception:
        uid = None
    connection.execute(
        db.insert(CharterersChangeLog).values(charterer_id=target.charterer_id, change_type='INSERT', user_id=uid)
    )

@event.listens_for(Charterers, 'after_update')
def log_charterers_update(mapper, connection, target):
    try:
        from flask_login import current_user
        uid = current_user.user_id if current_user.is_authenticated else None
    except Exception:
        uid = None
    connection.execute(
        db.insert(CharterersChangeLog).values(charterer_id=target.charterer_id, change_type='UPDATE', user_id=uid)
    )


# --- Триггеры задержек (RouteStops) ---
@event.listens_for(RouteStops, 'after_insert')
def handle_stop_insert(mapper, connection, target):
    """Автоматическое создание записи о задержке при добавлении остановки."""
    if target.actual_departure_time or target.actual_arrival_time:
        voyage = db.session.get(Voyage, target.voyage_id)
        if voyage:
            delay = calculate_delay_duration(
                target.planned_departure_time,
                target.actual_departure_time,
                target.planned_arrival_time,
                target.actual_arrival_time
            )
            if delay > 0 or target.delay_reason:
                try:
                    from flask_login import current_user
                    uid = current_user.user_id if current_user.is_authenticated else None
                except Exception:
                    uid = None
                connection.execute(
                    db.insert(DelayReport).values(
                        ship_id=voyage.ship_id,
                        port_id=target.port_id,
                        delay_reason=target.delay_reason,
                        delay_duration=delay,
                        change_type='INSERT',
                        user_id=uid,
                        stop_id=target.stop_id
                    )
                )


@event.listens_for(RouteStops, 'after_update')
def handle_stop_update(mapper, connection, target):
    """Автоматическое обновление записи о задержке."""
    if target.actual_departure_time or target.actual_arrival_time:
        voyage = db.session.get(Voyage, target.voyage_id)
        if voyage:
            delay = calculate_delay_duration(
                target.planned_departure_time,
                target.actual_departure_time,
                target.planned_arrival_time,
                target.actual_arrival_time
            )
            try:
                from flask_login import current_user
                uid = current_user.user_id if current_user.is_authenticated else None
            except Exception:
                uid = None
            connection.execute(
                db.update(DelayReport).where(DelayReport.stop_id == target.stop_id).values(
                    ship_id=voyage.ship_id,
                    port_id=target.port_id,
                    delay_reason=target.delay_reason,
                    delay_duration=delay,
                    change_type='UPDATE',
                    user_id=uid
                )
            )


@event.listens_for(RouteStops, 'after_delete')
def handle_stop_delete(mapper, connection, target):
    """Автоматическое удаление записи о задержке при удалении остановки."""
    connection.execute(
        db.delete(DelayReport).where(DelayReport.stop_id == target.stop_id)
    )
