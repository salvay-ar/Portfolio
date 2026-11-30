from getpass import getpass
from flask import Flask, render_template, redirect, url_for, flash, send_from_directory, request
from flask_login import LoginManager, login_user, logout_user, login_required
from flask_wtf.csrf import CSRFProtect
from config import Config
from models import db, Usuario, Perfil, Experiencia, Educacion, Habilidad, Proyecto, RedSocial
from forms import LoginForm
from crud import admin, SECCIONES

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)
CSRFProtect(app)
app.register_blueprint(admin)

login_manager = LoginManager(app)
login_manager.login_view = "login"


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(Usuario, int(user_id))


@app.context_processor
def inyectar_admin():
    """Deja disponibles en todos los templates la descripción de secciones editables."""
    return {"secciones": SECCIONES, "valores": lambda tipo, obj: SECCIONES[tipo].valores(obj)}


@app.errorhandler(413)
def archivo_muy_grande(e):
    flash("La imagen supera el límite de 8 MB", "error")
    return redirect(request.referrer or url_for("index"))


@app.route("/")
def index():
    return render_template(
        "index.html",
        perfil=Perfil.query.first(),
        redes=RedSocial.query.order_by(RedSocial.id).all(),
        experiencias=Experiencia.query.order_by(Experiencia.orden).all(),
        estudios=Educacion.query.order_by(Educacion.orden).all(),
        habilidades=Habilidad.query.order_by(Habilidad.orden).all(),
        proyectos=Proyecto.query.order_by(Proyecto.orden).all(),
    )


@app.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = Usuario.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            return redirect(url_for("index"))
        flash("Usuario o contraseña incorrectos")
    return render_template("login.html", form=form)


@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("index"))


@app.route("/cv")
def cv():
    return send_from_directory("static", "cv.pdf")


@app.cli.command("init-db")
def init_db():
    db.create_all()
    if not Usuario.query.first():
        u = Usuario(username="admin")
        u.set_password(getpass("Contraseña para admin: "))
        db.session.add(u)
        db.session.flush()
        db.session.add(Perfil(usuario_id=u.id, nombre="Tu Nombre", titulo="Desarrollador Web & Artista Digital"))
        db.session.commit()
    print("Listo")


@app.cli.command("set-password")
def set_password():
    u = Usuario.query.filter_by(username="admin").first()
    u.set_password(getpass("Nueva contraseña: "))
    db.session.commit()
    print("Contraseña actualizada")


if __name__ == "__main__":
    app.run(debug=True)
