import os
import re
import uuid
from datetime import date

from flask import Blueprint, request, redirect, url_for, flash, current_app, abort
from flask_login import login_required, current_user
from PIL import Image, ImageOps, UnidentifiedImageError
from sqlalchemy import func

from models import db, Perfil, Experiencia, Educacion, Habilidad, Proyecto, RedSocial

admin = Blueprint("admin", __name__, url_prefix="/admin")

EXTENSIONES = {"png", "jpg", "jpeg", "jpe", "jfif", "webp", "gif", "bmp"}
ICONOS = [
    ("fa-brands fa-github", "GitHub"), ("fa-brands fa-linkedin", "LinkedIn"),
    ("fa-brands fa-artstation", "ArtStation"), ("fa-brands fa-behance", "Behance"),
    ("fa-brands fa-instagram", "Instagram"), ("fa-brands fa-figma", "Figma"),
    ("fa-brands fa-youtube", "YouTube"), ("fa-brands fa-x-twitter", "X"),
    ("fa-brands fa-pinterest", "Pinterest"), ("fa-solid fa-envelope", "Email"),
    ("fa-solid fa-globe", "Sitio web"),
]


def campo(nombre, etiqueta, tipo="text", req=False, max=None, opciones=None, minimo=None, maximo=None):
    return dict(nombre=nombre, etiqueta=etiqueta, tipo=tipo, req=req, max=max,
                opciones=opciones or [], minimo=minimo, maximo=maximo)


class SeccionAdmin:

    def __init__(self, titulo, modelo, campos, ancla, imagenes=(), puede_crear=True):
        self.titulo = titulo
        self.modelo = modelo
        self.campos = campos
        self.ancla = ancla
        self.imagenes = list(imagenes)
        self.puede_crear = puede_crear

    def leer(self, form):
        datos, errores = {}, []
        for c in self.campos:
            n, etiq = c["nombre"], c["etiqueta"]
            v = (form.get(n) or "").strip()
            if not v:
                if c["req"]:
                    errores.append(f"«{etiq}» es obligatorio")
                datos[n] = None
                continue
            if c["max"] and len(v) > c["max"]:
                errores.append(f"«{etiq}» admite hasta {c['max']} caracteres")
                continue
            if c["tipo"] == "number":
                try:
                    v = int(v)
                except ValueError:
                    errores.append(f"«{etiq}» debe ser un número")
                    continue
                if not (c["minimo"] <= v <= c["maximo"]):
                    errores.append(f"«{etiq}» debe estar entre {c['minimo']} y {c['maximo']}")
                    continue
            elif c["tipo"] == "date":
                try:
                    v = date.fromisoformat(v)
                except ValueError:
                    errores.append(f"«{etiq}» no es una fecha válida")
                    continue
            elif c["tipo"] == "url":

                if not re.match(r"^(https?://|mailto:)", v, re.I):
                    errores.append(f"«{etiq}» debe empezar con http://, https:// o mailto:")
                    continue
            elif c["tipo"] == "select":
                if v not in [o[0] for o in c["opciones"]]:
                    errores.append(f"«{etiq}» tiene un valor no permitido")
                    continue
            datos[n] = v
        return datos, errores

    def valores(self, obj):

        out = {}
        for c in self.campos:
            v = getattr(obj, c["nombre"])
            out[c["nombre"]] = v.isoformat() if isinstance(v, date) else ("" if v is None else v)
        return out


SECCIONES = {
    "perfil": SeccionAdmin("perfil", Perfil, [
        campo("nombre", "Nombre", req=True, max=100),
        campo("titulo", "Título", max=100),
        campo("descripcion", "Sobre mí", "textarea"),
    ], "sobre-mi", imagenes=[("foto", "Foto de perfil"), ("banner", "Banner")], puede_crear=False),

    "experiencia": SeccionAdmin("experiencia", Experiencia, [
        campo("empresa", "Empresa", req=True, max=100),
        campo("puesto", "Puesto", max=100),
        campo("periodo", "Período", max=50),
        campo("descripcion", "Descripción", "textarea"),
    ], "experiencia", imagenes=[("logo", "Logo")]),

    "educacion": SeccionAdmin("estudio", Educacion, [
        campo("institucion", "Institución", req=True, max=100),
        campo("titulo", "Carrera / título", max=100),
        campo("periodo", "Período", max=50),
        campo("descripcion", "Descripción", "textarea"),
    ], "educacion", imagenes=[("logo", "Logo")]),

    "habilidad": SeccionAdmin("habilidad", Habilidad, [
        campo("nombre", "Nombre", req=True, max=50),
        campo("porcentaje", "Dominio (0-100)", "number", True, minimo=0, maximo=100),
        campo("tipo", "Tipo", "select", True, opciones=[("hard", "Hard skill"), ("soft", "Soft skill"), ("idioma", "Idioma")]),
    ], "skills"),

    "proyecto": SeccionAdmin("proyecto / obra", Proyecto, [
        campo("nombre", "Nombre", req=True, max=100),
        campo("categoria", "Categoría", "select", True, opciones=[("codigo", "Código"), ("arte", "Arte digital")]),
        campo("fecha", "Fecha", "date"),
        campo("link", "Link (repo o evidencia)", "url", max=255),
        campo("descripcion", "Descripción", "textarea"),
    ], "proyectos", imagenes=[("imagen", "Imagen")]),

    "red_social": SeccionAdmin("red social", RedSocial, [
        campo("nombre", "Nombre", req=True, max=50),
        campo("url", "Link", "url", True, max=255),
        campo("icono", "Ícono", "select", True, opciones=ICONOS),
    ], "sobre-mi"),
}


def _carpeta():
    return os.path.join(current_app.static_folder, "img", "uploads")


def guardar_imagen(archivo):

    nombre = archivo.filename or ""
    ext = nombre.rsplit(".", 1)[-1].lower() if "." in nombre else ""
    if ext not in EXTENSIONES:
        raise ValueError("Formato no permitido (usá JPG, PNG, WEBP o GIF)")
    try:
        img = Image.open(archivo.stream)
        img = ImageOps.exif_transpose(img)
        img.thumbnail((1600, 1600))
        img = img.convert("RGBA" if img.mode in ("RGBA", "LA", "P") else "RGB")
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
        raise ValueError("El archivo no es una imagen válida")
    os.makedirs(_carpeta(), exist_ok=True)
    nuevo = f"{uuid.uuid4().hex}.webp"
    img.save(os.path.join(_carpeta(), nuevo), "WEBP", quality=82)
    return f"uploads/{nuevo}"


def borrar_imagen(ruta):

    if ruta and ruta.startswith("uploads/"):
        path = os.path.join(_carpeta(), os.path.basename(ruta))
        if os.path.exists(path):
            os.remove(path)


def _seccion(tipo):
    sec = SECCIONES.get(tipo)
    if sec is None:
        abort(404)
    return sec


@admin.route("/<tipo>/guardar", methods=["POST"], defaults={"id": None})
@admin.route("/<tipo>/<int:id>/guardar", methods=["POST"])
@login_required
def guardar(tipo, id):
    sec = _seccion(tipo)
    if id is None:
        if not sec.puede_crear:
            abort(404)
        obj, nuevo = sec.modelo(), True
        obj.usuario_id = current_user.id
    else:
        obj, nuevo = db.get_or_404(sec.modelo, id), False
        if getattr(obj, "usuario_id", None) != current_user.id:
            abort(403)

    datos, errores = sec.leer(request.form)
    if errores:
        flash(" · ".join(errores), "error")
        return redirect(url_for("index", _anchor=sec.ancla))

    nuevas = {}
    for col, _ in sec.imagenes:
        archivo = request.files.get(col)
        if archivo and archivo.filename:
            try:
                nuevas[col] = guardar_imagen(archivo)
            except ValueError as e:
                for ruta in nuevas.values():
                    borrar_imagen(ruta)
                flash(str(e), "error")
                return redirect(url_for("index", _anchor=sec.ancla))

    for k, v in datos.items():
        setattr(obj, k, v)
    for col, ruta in nuevas.items():
        borrar_imagen(getattr(obj, col))
        setattr(obj, col, ruta)
    if nuevo:
        if hasattr(sec.modelo, "orden"):
            maximo = db.session.query(func.max(sec.modelo.orden)).filter(
                sec.modelo.usuario_id == current_user.id).scalar() or 0
            obj.orden = maximo + 1
        db.session.add(obj)
    db.session.commit()
    flash("Cambios guardados", "ok")
    ancla = "galeria" if tipo == "proyecto" and obj.categoria == "arte" else sec.ancla
    return redirect(url_for("index", _anchor=ancla))


@admin.route("/<tipo>/<int:id>/eliminar", methods=["POST"])
@login_required
def eliminar(tipo, id):
    sec = _seccion(tipo)
    if not sec.puede_crear:
        abort(404)
    obj = db.get_or_404(sec.modelo, id)
    if getattr(obj, "usuario_id", None) != current_user.id:
        abort(403)
    for col, _ in sec.imagenes:
        borrar_imagen(getattr(obj, col))
    db.session.delete(obj)
    db.session.commit()
    flash("Elemento eliminado", "ok")
    return redirect(url_for("index", _anchor=sec.ancla))
