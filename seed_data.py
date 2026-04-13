from app import create_app, db
from app.models import Client, Order, Material, User
from werkzeug.security import generate_password_hash

app = create_app()

with app.app_context():
    db.drop_all()
    db.create_all()
    
    # Пользователи
    users = [
        User(username='admin', password=generate_password_hash('admin123'), role='admin'),
        User(username='rub', password=generate_password_hash('rub123'), role='worker')
    ]
    for user in users:
        db.session.add(user)
    
    # Клиенты
    clients = [
        Client(name="Иванова Анна", phone="+7-999-123-4567", email="anna@example.com"),
        Client(name="Петров Сергей", phone="+7-999-234-5678", email="sergey@example.com"),
    ]
    for client in clients:
        db.session.add(client)
    db.session.commit()
    
    # Материалы (с большими остатками)
    materials = [
        Material(name="Шёлк", quantity=50, unit="м", price_per_unit=800),
        Material(name="Хлопок", quantity=100, unit="м", price_per_unit=300),
        Material(name="Подкладка", quantity=80, unit="м", price_per_unit=200),
        Material(name="Молнии", quantity=50, unit="шт", price_per_unit=50),
        Material(name="Пуговицы", quantity=200, unit="шт", price_per_unit=10),
        Material(name="Нитки", quantity=30, unit="шт", price_per_unit=30)
    ]
    for material in materials:
        db.session.add(material)
    db.session.commit()
    
    # Заказы
    orders = [
        Order(client_id=1, description="Вечернее платье, цвет синий", status="принят", total_price=5000),
        Order(client_id=2, description="Мужской костюм, размер 52", status="пошив", total_price=8000),
    ]
    for order in orders:
        db.session.add(order)
    db.session.commit()
    
    print("✅ База данных готова!")
    print("\n👤 Пользователи:")
    print("   - admin / admin123 (администратор)")
    print("   - rub / rub123 (работник)")
    print(f"\n📦 Материалов на складе: {Material.query.count()}")
    for m in Material.query.all():
        print(f"   - {m.name}: {m.quantity} {m.unit} по {m.price_per_unit} руб.")
    print(f"\n👗 Заказов: {Order.query.count()}")