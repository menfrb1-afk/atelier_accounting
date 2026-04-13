# Система учёта ателье

## Функционал
- Управление заказами (CRUD)
- Изменение статусов заказов
- Складской учёт материалов
- Финансовые отчёты

## Установка
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python seed_data.py
python run.py