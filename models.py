from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.orm import declared_attr

db = SQLAlchemy()


#ABSTRACCIÓN
class ItemSeccion(db.Model):
    __abstract__ = True  #SQLAlchemy no crea tabla para esta clase
    id = db.Column(db.Integer, primary_key=True)
    orden = db.Column(db.Integer, default=0)
    
    @declared_attr
    def usuario_id(cls):
        return db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)
    
    def titulo_visible(self):
        raise NotImplementedError("Cada sección define su título")

    def to_dict(self):
        return {"id": self.id, "titulo": self.titulo_visible()}


#HERENCIA
class Experiencia(ItemSeccion):
    __tablename__ = "experiencia"
    empresa = db.Column(db.String(100), nullable=False)
    puesto = db.Column(db.String(100))
    descripcion = db.Column(db.Text)
    periodo = db.Column(db.String(50))
    logo = db.Column(db.String(255))

    #POLIMORFISMO
    def titulo_visible(self):
        return f"{self.puesto} en {self.empresa}"


class Educacion(ItemSeccion):
    __tablename__ = "educacion"
    institucion = db.Column(db.String(100), nullable=False)
    titulo = db.Column(db.String(100))
    descripcion = db.Column(db.Text)
    periodo = db.Column(db.String(50))
    logo = db.Column(db.String(255))
    
    #POLIMORFISMO
    def titulo_visible(self):
        return f"{self.titulo} - {self.institucion}"


class Proyecto(ItemSeccion):
    __tablename__ = "proyecto"
    nombre = db.Column(db.String(100), nullable=False)
    fecha = db.Column(db.Date)
    descripcion = db.Column(db.Text)
    link = db.Column(db.String(255))
    imagen = db.Column(db.String(255))
    categoria = db.Column(db.Enum("codigo", "arte"), default="codigo")
    
    #POLIMORFISMO
    def titulo_visible(self):
        return self.nombre


class Habilidad(ItemSeccion):
    __tablename__ = "habilidad"
    nombre = db.Column(db.String(50), nullable=False)
    porcentaje = db.Column(db.Integer, nullable=False)
    tipo = db.Column(db.Enum("hard", "soft", "idioma"), nullable=False)

    def titulo_visible(self):
        return f"{self.nombre} ({self.porcentaje}%)"


class RedSocial(db.Model):
    __tablename__ = "red_social"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(50), nullable=False)
    url = db.Column(db.String(255), nullable=False)
    icono = db.Column(db.String(50))
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)

class Usuario(UserMixin, db.Model):
    __tablename__ = "usuario"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    
    #ENCAPSULAMIENTO
    _password_hash = db.Column("password_hash", db.String(255), nullable=False)

    def set_password(self, password):
        self._password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self._password_hash, password)


class Perfil(db.Model):
    __tablename__ = "perfil"
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)
    nombre = db.Column(db.String(100), nullable=False)
    titulo = db.Column(db.String(100))
    descripcion = db.Column(db.Text)
    foto = db.Column(db.String(255))
    banner = db.Column(db.String(255))
    logo = db.Column(db.String(255))
