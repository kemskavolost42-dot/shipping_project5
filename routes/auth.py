from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User
from functools import wraps

bp = Blueprint('auth', __name__)

# Декораторы доступа
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if current_user.is_authenticated and current_user.role == 'admin':
            return f(*args, **kwargs)
        else:
            flash('У вас нет прав доступа к этой странице.', 'danger')
            return redirect(url_for('main.index'))
    return decorated_function

def customer_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if current_user.is_authenticated and current_user.role in ['customer', 'admin']:
            return f(*args, **kwargs)
        else:
            flash('У вас нет прав доступа. Требуется роль заказчика.', 'danger')
            return redirect(url_for('main.index'))
    return decorated_function

def user_or_admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if current_user.is_authenticated and current_user.role in ['user', 'admin']:
            return f(*args, **kwargs)
        else:
            flash('У вас нет прав доступа.', 'danger')
            return redirect(url_for('main.index'))
    return decorated_function

# ============================================================
# СТРАНИЦЫ АВТОРИЗАЦИИ
# ============================================================

@bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            flash('Вы успешно вошли в систему!', 'success')
            return redirect(url_for('main.index'))
        flash('Неверное имя пользователя или пароль', 'danger')
    return render_template('login.html')

@bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Вы успешно вышли из системы.', 'success')
    return redirect(url_for('main.index'))

@bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        role = request.form.get('role', 'user')

        if role not in ['user', 'customer']:
            role = 'user'

        if len(password) < 4:
            flash('Пароль слишком короткий. Минимум 4 символа.', 'danger')
            return redirect(url_for('auth.register'))

        if User.query.filter_by(username=username).first():
            flash('Пользователь с таким именем уже существует.', 'danger')
            return redirect(url_for('auth.register'))

        user = User(username=username, role=role)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        login_user(user)
        flash('Вы успешно зарегистрировались!', 'success')
        return redirect(url_for('main.index'))

    return render_template('register.html')

# ============================================================
# СТРАНИЦЫ РОЛЕЙ
# ============================================================

# --- Администратор ---
@bp.route('/ships')
@login_required
@admin_required
def ships_page():
    return render_template('ships.html')

@bp.route('/ports')
@login_required
@admin_required
def ports_page():
    return render_template('ports.html')

@bp.route('/charterers')
@login_required
@admin_required
def charterers_page():
    return render_template('charterers.html')

@bp.route('/cargo')
@login_required
@admin_required
def cargo_page():
    return render_template('cargo.html')

@bp.route('/crew')
@login_required
@admin_required
def crew_page():
    return render_template('crew.html')

@bp.route('/voyage')
@login_required
@admin_required
def voyage_page():
    return render_template('voyage.html')

@bp.route('/orders')
@login_required
@admin_required
def orders_page():
    return render_template('orders.html')

@bp.route('/cargotypes')
@login_required
@admin_required
def cargotypes_page():
    return render_template('cargotypes.html')

@bp.route('/voyagetypes')
@login_required
@admin_required
def voyagetypes_page():
    return render_template('voyagetypes.html')

# --- Все авторизованные ---
@bp.route('/delayreport')
@login_required
def delayreport_page():
    return render_template('delayreport.html')

@bp.route('/coordinatesreport')
@login_required
def coordinatesreport_page():
    return render_template('coordinatesreport.html')

# --- Обычный пользователь (пассажир) ---
@bp.route('/tickets')
@login_required
@user_or_admin_required
def tickets_page():
    return render_template('tickets.html')

@bp.route('/mytickets')
@login_required
@user_or_admin_required
def mytickets_page():
    return render_template('mytickets.html')

# --- Заказчик ---
@bp.route('/transport_orders')
@login_required
@customer_required
def transport_orders_page():
    return render_template('transport_orders.html')

@bp.route('/mytransportorders')
@login_required
@customer_required
def mytransportorders_page():
    return render_template('mytransportorders.html')
