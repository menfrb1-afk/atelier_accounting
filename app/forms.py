from flask_wtf import FlaskForm
from wtforms import StringField, FloatField, SelectField, SubmitField, TextAreaField, PasswordField, SelectMultipleField
from wtforms.validators import DataRequired, NumberRange, Optional, Length

class LoginForm(FlaskForm):
    username = StringField('Логин', validators=[DataRequired()])
    password = PasswordField('Пароль', validators=[DataRequired()])
    submit = SubmitField('Войти')

class OrderForm(FlaskForm):
    client_name = StringField('Имя клиента', validators=[DataRequired(), Length(max=100)])
    client_phone = StringField('Телефон', validators=[Optional(), Length(max=20)])
    client_email = StringField('Email', validators=[Optional(), Length(max=100)])
    description = TextAreaField('Описание заказа', validators=[DataRequired(), Length(max=200)])
    total_price = FloatField('Цена для клиента (руб.)', validators=[DataRequired(), NumberRange(min=0)])
    status = SelectField('Статус', choices=[
        ('принят', 'Принят'),
        ('раскрой', 'На раскрое'),
        ('пошив', 'В пошиве'),
        ('готов', 'Готов к выдаче'),
        ('выдан', 'Выдан')
    ], default='принят')
    submit = SubmitField('Создать заказ')

class MaterialForm(FlaskForm):
    name = StringField('Название материала', validators=[DataRequired(), Length(max=100)])
    quantity = FloatField('Количество', validators=[DataRequired(), NumberRange(min=0)])
    unit = SelectField('Единица измерения', choices=[
        ('м', 'Метры'),
        ('шт', 'Штуки'),
        ('кг', 'Килограммы')
    ], default='м')
    price_per_unit = FloatField('Цена за единицу (руб.)', validators=[DataRequired(), NumberRange(min=0)])
    submit = SubmitField('Добавить материал')

class MaterialExpenseForm(FlaskForm):
    """Форма для списания материалов на заказ"""
    material_id = SelectField('Материал', coerce=int, validators=[DataRequired()])
    quantity = FloatField('Количество', validators=[DataRequired(), NumberRange(min=0.1)])
    submit = SubmitField('Списать материал')