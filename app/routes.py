from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from app import db
from app.models import Client, Order, Material, User, MaterialExpense
from app.forms import OrderForm, MaterialForm, LoginForm, MaterialExpenseForm

bp = Blueprint('main', __name__)

def admin_required(func):
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('Доступ запрещён. Требуются права администратора', 'error')
            return redirect(url_for('main.index'))
        return func(*args, **kwargs)
    wrapper.__name__ = func.__name__
    return wrapper

@bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and check_password_hash(user.password, form.password.data):
            login_user(user)
            flash(f'Добро пожаловать, {user.username}!', 'success')
            return redirect(url_for('main.index'))
        else:
            flash('Неверный логин или пароль', 'error')
    
    return render_template('login.html', form=form)

@bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Вы вышли из системы', 'info')
    return redirect(url_for('main.login'))

@bp.route('/')
@login_required
def index():
    orders = Order.query.order_by(Order.created_at.desc()).all()
    return render_template('orders.html', orders=orders)

@bp.route('/orders')
@login_required
def orders():
    orders = Order.query.order_by(Order.created_at.desc()).all()
    return render_template('orders.html', orders=orders)

@bp.route('/order/<int:order_id>')
@login_required
def order_detail(order_id):
    order = Order.query.get_or_404(order_id)
    expense_form = MaterialExpenseForm()
    # Заполняем выбор материалов только теми, у которых есть остаток
    expense_form.material_id.choices = [(m.id, f"{m.name} (в наличии: {m.quantity} {m.unit})") 
                                         for m in Material.query.filter(Material.quantity > 0).all()]
    return render_template('order_detail.html', order=order, expense_form=expense_form)

@bp.route('/order/create', methods=['GET', 'POST'])
@login_required
def create_order():
    form = OrderForm()
    if form.validate_on_submit():
        client = Client.query.filter_by(name=form.client_name.data).first()
        if not client:
            client = Client(
                name=form.client_name.data,
                phone=form.client_phone.data,
                email=form.client_email.data
            )
            db.session.add(client)
            db.session.commit()
        
        order = Order(
            client_id=client.id,
            description=form.description.data,
            total_price=form.total_price.data,
            status=form.status.data
        )
        db.session.add(order)
        db.session.commit()
        
        flash(f'Заказ #{order.id} успешно создан! Теперь можно добавить материалы', 'success')
        return redirect(url_for('main.order_detail', order_id=order.id))
    
    return render_template('create_order.html', form=form)

# Списание материалов на заказ
@bp.route('/order/<int:order_id>/add_material', methods=['POST'])
@login_required
def add_material_to_order(order_id):
    order = Order.query.get_or_404(order_id)
    form = MaterialExpenseForm()
    form.material_id.choices = [(m.id, f"{m.name} (в наличии: {m.quantity} {m.unit})") 
                                 for m in Material.query.filter(Material.quantity > 0).all()]
    
    if form.validate_on_submit():
        material = Material.query.get(form.material_id.data)
        quantity = form.quantity.data
        
        if material.quantity < quantity:
            flash(f'Недостаточно материала! В наличии: {material.quantity} {material.unit}', 'error')
            return redirect(url_for('main.order_detail', order_id=order.id))
        
        # Списываем материал
        material.quantity -= quantity
        
        # Записываем расход
        expense = MaterialExpense(
            order_id=order.id,
            material_id=material.id,
            quantity=quantity,
            price_at_time=material.price_per_unit
        )
        db.session.add(expense)
        
        # Пересчитываем себестоимость и прибыль
        order.calculate_profit()
        db.session.commit()
        
        flash(f'Списано {quantity} {material.unit} материала "{material.name}" на сумму {expense.total_cost} руб.', 'success')
    else:
        flash('Ошибка при списании материала', 'error')
    
    return redirect(url_for('main.order_detail', order_id=order.id))

# Удаление расхода материала
@bp.route('/expense/delete/<int:expense_id>', methods=['POST'])
@login_required
@admin_required
def delete_expense(expense_id):
    expense = MaterialExpense.query.get_or_404(expense_id)
    order_id = expense.order_id
    order = Order.query.get(order_id)
    
    # Возвращаем материал на склад
    material = expense.material
    material.quantity += expense.quantity
    
    db.session.delete(expense)
    order.calculate_profit()
    db.session.commit()
    
    flash(f'Расход материала отменён, материал возвращён на склад', 'success')
    return redirect(url_for('main.order_detail', order_id=order_id))

@bp.route('/order/status/<int:order_id>', methods=['POST'])
@login_required
def update_status(order_id):
    order = Order.query.get_or_404(order_id)
    new_status = request.form.get('status')
    
    if new_status:
        order.status = new_status
        db.session.commit()
        flash(f'Статус заказа #{order.id} изменён на "{new_status}"', 'success')
    
    return redirect(url_for('main.orders'))

@bp.route('/order/complete/<int:order_id>', methods=['POST'])
@login_required
def complete_order(order_id):
    order = Order.query.get_or_404(order_id)
    
    if current_user.role != 'admin':
        flash('Только администратор может выдавать заказы!', 'error')
        return redirect(url_for('main.orders'))
    
    order.status = 'выдан'
    db.session.commit()
    flash(f'Заказ #{order.id} выдан клиенту!', 'success')
    return redirect(url_for('main.orders'))

@bp.route('/order/delete/<int:order_id>', methods=['POST'])
@login_required
@admin_required
def delete_order(order_id):
    order = Order.query.get_or_404(order_id)
    db.session.delete(order)
    db.session.commit()
    flash(f'Заказ #{order.id} удалён', 'warning')
    return redirect(url_for('main.orders'))

@bp.route('/materials')
@login_required
def materials():
    materials = Material.query.order_by(Material.name).all()
    return render_template('materials.html', materials=materials)

@bp.route('/material/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_material():
    form = MaterialForm()
    if form.validate_on_submit():
        material = Material(
            name=form.name.data,
            quantity=form.quantity.data,
            unit=form.unit.data,
            price_per_unit=form.price_per_unit.data
        )
        db.session.add(material)
        db.session.commit()
        flash(f'Материал "{material.name}" добавлен на склад', 'success')
        return redirect(url_for('main.materials'))
    return render_template('add_material.html', form=form)

@bp.route('/report')
@login_required
def report():
    total_orders = Order.query.count()
    total_revenue = db.session.query(db.func.sum(Order.total_price)).scalar() or 0
    total_material_cost = db.session.query(db.func.sum(Order.material_cost)).scalar() or 0
    total_profit = db.session.query(db.func.sum(Order.profit)).scalar() or 0
    active_orders = Order.query.filter(Order.status != 'выдан').count()
    completed_orders = Order.query.filter_by(status='выдан').count()
    
    stats = {
        'total_orders': total_orders,
        'total_revenue': total_revenue,
        'total_material_cost': total_material_cost,
        'total_profit': total_profit,
        'active_orders': active_orders,
        'completed_orders': completed_orders
    }
    
    return render_template('report.html', stats=stats)