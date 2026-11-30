from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, TextAreaField, IntegerField, SelectField
from wtforms.validators import DataRequired, Length, NumberRange, Optional


class LoginForm(FlaskForm):
    username = StringField("Usuario", validators=[DataRequired(), Length(max=50)])
    password = PasswordField("Contraseña", validators=[DataRequired()])


class PerfilForm(FlaskForm):
    nombre = StringField("Nombre", validators=[DataRequired(), Length(max=100)])
    titulo = StringField("Título", validators=[Optional(), Length(max=100)])
    descripcion = TextAreaField("Sobre mí", validators=[Optional()])


class HabilidadForm(FlaskForm):
    nombre = StringField("Nombre", validators=[DataRequired()])
    porcentaje = IntegerField("Porcentaje", validators=[NumberRange(0, 100)])
    tipo = SelectField("Tipo", choices=[("hard", "Hard"), ("soft", "Soft"), ("idioma", "Idioma")])
