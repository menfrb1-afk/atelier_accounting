from app import db, login_manager
from datetime import datetime
from flask_login import UserMixin

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), default='worker')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Client(db.Model):
    __tablename__ = 'clients'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20))
    email = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    orders = db.relationship('Order', backref='client', lazy=True, cascade='all, delete-orphan')

class Material(db.Model):
    __tablename__ = 'materials'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.Float, default=0.0)
    unit = db.Column(db.String(10), default='м')
    price_per_unit = db.Column(db.Float, default=0.0)
    
    # Связь с затратами
    expenses = db.relationship('MaterialExpense', backref='material', lazy=True, cascade='all, delete-orphan')
    
    @property
    def total_value(self):
        return self.quantity * self.price_per_unit

class MaterialExpense(db.Model):
    """Расход материала на конкретный заказ"""
    __tablename__ = 'material_expenses'
    
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False)
    material_id = db.Column(db.Integer, db.ForeignKey('materials.id'), nullable=False)
    quantity = db.Column(db.Float, nullable=False)  # сколько потратили
    price_at_time = db.Column(db.Float, default=0.0)  # цена на момент списания
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    @property
    def total_cost(self):
        return self.quantity * self.price_at_time

class Order(db.Model):
    __tablename__ = 'orders'
    
    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey('clients.id'), nullable=False)
    description = db.Column(db.String(200), nullable=False)
    status = db.Column(db.String(20), default='принят')
    total_price = db.Column(db.Float, default=0.0)
    material_cost = db.Column(db.Float, default=0.0)  # себестоимость материалов
    profit = db.Column(db.Float, default=0.0)  # прибыль = total_price - material_cost
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Связь с затратами материалов
    material_expenses = db.relationship('MaterialExpense', backref='order', lazy=True, cascade='all, delete-orphan')
    
    def calculate_profit(self):
        self.material_cost = sum(exp.total_cost for exp in self.material_expenses)
        self.profit = self.total_price - self.material_cost
        return self.profit