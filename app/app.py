"""Aplicación base para la Tarea 4: login + CRUD de productos (Flask + SQLite)."""
import os
import sqlite3
from functools import wraps
from flask import (Flask, redirect, render_template_string, request,
                   session, url_for, g)

USUARIO_VALIDO = "admin"
CLAVE_VALIDA = "admin123"
NOMBRE_MAX = 50
PRECIO_MAX = 1_000_000
STOCK_MAX = 10_000

BASE = """
<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Inventario - {{ titulo }}</title>
<style>
 :root{
   --azul:#2f6fed; --azul-osc:#1f4fb8; --gris-fondo:#f4f6fb;
   --gris-borde:#e1e5ee; --texto:#1f2430; --texto-suave:#6b7280;
   --verde:#1b7a3d; --rojo:#c0263f;
 }
 *{box-sizing:border-box}
 body{
   font-family:"Segoe UI",system-ui,Arial,sans-serif;
   margin:0; background:var(--gris-fondo); color:var(--texto);
 }
 nav{
   background:#fff; border-bottom:1px solid var(--gris-borde);
   padding:.9rem 2rem; display:flex; gap:1.6rem; align-items:center;
 }
 nav a{
   color:var(--texto-suave); text-decoration:none; font-weight:600;
   font-size:.92rem; padding:.3rem .2rem;
 }
 nav a:hover{color:var(--azul)}
 main{max-width:860px; margin:2rem auto; padding:0 1.5rem}
 h1{font-size:1.5rem; margin:0 0 1.1rem}
 table{
   border-collapse:collapse; width:100%; margin-top:1rem;
   background:#fff; border-radius:10px; overflow:hidden;
   box-shadow:0 1px 3px rgba(20,25,40,.08);
 }
 th,td{padding:.65rem 1rem; text-align:left; font-size:.93rem}
 th{
   background:var(--gris-fondo); color:var(--texto-suave);
   font-weight:600; text-transform:uppercase; font-size:.75rem;
   letter-spacing:.04em;
 }
 tr+tr td{border-top:1px solid var(--gris-borde)}
 .error{color:var(--rojo); font-weight:600; background:#fdecee;
   border:1px solid #f5c2cb; padding:.6rem .9rem; border-radius:8px;
   display:inline-block}
 .ok{color:var(--verde); font-weight:600; background:#e9f7ee;
   border:1px solid #bfe6cd; padding:.6rem .9rem; border-radius:8px;
   display:inline-block}
 form{background:#fff; padding:1.4rem; border-radius:10px; max-width:360px;
   box-shadow:0 1px 3px rgba(20,25,40,.08)}
 label{display:block; margin-top:1rem; font-size:.85rem; font-weight:600;
   color:var(--texto-suave)}
 input{
   padding:.5rem .6rem; width:100%; margin-top:.3rem;
   border:1px solid var(--gris-borde); border-radius:6px; font-size:.95rem;
 }
 input:focus{outline:none; border-color:var(--azul)}
 button,.btn{
   appearance:none; -webkit-appearance:none; box-shadow:none;
   padding:.5rem 1.1rem; margin-top:1.1rem; cursor:pointer;
   background:var(--azul); color:#fff; border:none; border-radius:6px;
   font-weight:600; font-size:.9rem; font-family:inherit;
 }
 button:hover,.btn:hover{background:var(--azul-osc)}
 .eliminar{background:#fff; color:var(--rojo); border:1px solid #f0b4bd;
   margin-top:0; padding:.35rem .7rem; font-size:.82rem; box-shadow:none}
 .eliminar:hover{background:#fdecee}
 .editar{color:var(--azul); font-weight:600; font-size:.88rem; margin-right:.3rem}
 #vacio{color:var(--texto-suave); font-style:italic}
</style></head>
<body>
{% if session.get('usuario') %}
<nav>
 <a id="lnk-inicio" href="{{ url_for('listar') }}">Productos</a>
 <a id="lnk-nuevo" href="{{ url_for('nuevo') }}">Nuevo producto</a>
 <a id="lnk-logout" href="{{ url_for('logout') }}">Salir</a>
</nav>
{% endif %}
<main>
<h1>{{ titulo }}</h1>
{% if mensaje %}<p class="{{ clase }}" id="mensaje">{{ mensaje }}</p>{% endif %}
{{ contenido|safe }}
</main>
</body></html>
"""


def get_db(path):
    if "db" not in g:
        g.db = sqlite3.connect(path)
        g.db.row_factory = sqlite3.Row
    return g.db


def crear_app(db_path=None):
    app = Flask(__name__)
    app.secret_key = "tarea4-clave-local"
    db_path = db_path or os.environ.get("DB_PATH", "inventario.db")

    with sqlite3.connect(db_path) as con:
        con.execute("""CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            precio REAL NOT NULL,
            stock INTEGER NOT NULL)""")

    @app.teardown_appcontext
    def cerrar_db(_):
        db = g.pop("db", None)
        if db:
            db.close()

    def db():
        return get_db(db_path)

    def login_requerido(vista):
        @wraps(vista)
        def envoltura(*args, **kwargs):
            if not session.get("usuario"):
                return redirect(url_for("login"))
            return vista(*args, **kwargs)
        return envoltura

    def pagina(titulo, contenido, mensaje=None, clase="error"):
        return render_template_string(BASE, titulo=titulo, contenido=contenido,
                                      mensaje=mensaje, clase=clase)

    def validar(nombre, precio, stock):
        errores = []
        if not nombre:
            errores.append("El nombre es obligatorio.")
        elif len(nombre) > NOMBRE_MAX:
            errores.append(f"El nombre no puede superar {NOMBRE_MAX} caracteres.")
        try:
            p = float(precio)
            if p <= 0 or p > PRECIO_MAX:
                errores.append(f"El precio debe estar entre 0.01 y {PRECIO_MAX:,}.")
        except ValueError:
            errores.append("El precio debe ser un número.")
        try:
            s = int(stock)
            if s < 0 or s > STOCK_MAX:
                errores.append(f"El stock debe estar entre 0 y {STOCK_MAX:,}.")
        except ValueError:
            errores.append("El stock debe ser un número entero.")
        return errores

    FORM = """
    <form method="post">
      <label>Nombre <input id="nombre" name="nombre" value="{{ v.nombre }}"></label>
      <label>Precio <input id="precio" name="precio" value="{{ v.precio }}"></label>
      <label>Stock <input id="stock" name="stock" value="{{ v.stock }}"></label>
      <button id="btn-guardar" type="submit">Guardar</button>
    </form>"""

    @app.route("/login", methods=["GET", "POST"])
    def login():
        error = None
        if request.method == "POST":
            if (request.form.get("username") == USUARIO_VALIDO
                    and request.form.get("password") == CLAVE_VALIDA):
                session["usuario"] = USUARIO_VALIDO
                return redirect(url_for("listar"))
            error = "Usuario o contraseña incorrectos."
        contenido = """
        <form method="post">
          <label>Usuario <input id="username" name="username"></label>
          <label>Contraseña <input id="password" name="password" type="password"></label>
          <button id="btn-login" type="submit">Entrar</button>
        </form>"""
        return pagina("Iniciar sesión", contenido, error)

    @app.route("/logout")
    def logout():
        session.clear()
        return redirect(url_for("login"))

    @app.route("/")
    @login_requerido
    def listar():
        filas = db().execute("SELECT * FROM productos ORDER BY id").fetchall()
        cuerpo = ['<table id="tabla-productos"><tr><th>ID</th><th>Nombre</th>'
                  '<th>Precio</th><th>Stock</th><th>Acciones</th></tr>']
        for f in filas:
            cuerpo.append(
                f'<tr class="fila-producto"><td>{f["id"]}</td><td>{f["nombre"]}</td>'
                f'<td>{f["precio"]:.2f}</td><td>{f["stock"]}</td><td>'
                f'<a class="editar" href="/productos/{f["id"]}/editar">Editar</a> '
                f'<form style="display:inline" method="post" '
                f'action="/productos/{f["id"]}/eliminar">'
                f'<button class="eliminar" type="submit">Eliminar</button></form>'
                f'</td></tr>')
        cuerpo.append("</table>")
        if not filas:
            cuerpo.append('<p id="vacio">No hay productos registrados.</p>')
        return pagina("Productos", "".join(cuerpo),
                      request.args.get("ok"), clase="ok")

    @app.route("/productos/nuevo", methods=["GET", "POST"])
    @login_requerido
    def nuevo():
        v = {"nombre": "", "precio": "", "stock": ""}
        if request.method == "POST":
            v = {k: request.form.get(k, "").strip()
                 for k in ("nombre", "precio", "stock")}
            errores = validar(v["nombre"], v["precio"], v["stock"])
            if not errores:
                con = db()
                con.execute("INSERT INTO productos (nombre, precio, stock) VALUES (?,?,?)",
                            (v["nombre"], float(v["precio"]), int(v["stock"])))
                con.commit()
                return redirect(url_for("listar", ok="Producto creado."))
            return pagina("Nuevo producto",
                          render_template_string(FORM, v=v), " ".join(errores))
        return pagina("Nuevo producto", render_template_string(FORM, v=v))

    @app.route("/productos/<int:pid>/editar", methods=["GET", "POST"])
    @login_requerido
    def editar(pid):
        con = db()
        fila = con.execute("SELECT * FROM productos WHERE id=?", (pid,)).fetchone()
        if fila is None:
            return pagina("Error", "<p>Producto no encontrado.</p>"), 404
        v = {"nombre": fila["nombre"], "precio": fila["precio"], "stock": fila["stock"]}
        if request.method == "POST":
            v = {k: request.form.get(k, "").strip()
                 for k in ("nombre", "precio", "stock")}
            errores = validar(v["nombre"], v["precio"], v["stock"])
            if not errores:
                con.execute("UPDATE productos SET nombre=?, precio=?, stock=? WHERE id=?",
                            (v["nombre"], float(v["precio"]), int(v["stock"]), pid))
                con.commit()
                return redirect(url_for("listar", ok="Producto actualizado."))
            return pagina("Editar producto",
                          render_template_string(FORM, v=v), " ".join(errores))
        return pagina("Editar producto", render_template_string(FORM, v=v))

    @app.route("/productos/<int:pid>/eliminar", methods=["POST"])
    @login_requerido
    def eliminar(pid):
        con = db()
        con.execute("DELETE FROM productos WHERE id=?", (pid,))
        con.commit()
        return redirect(url_for("listar", ok="Producto eliminado."))

    return app


if __name__ == "__main__":
    crear_app().run(debug=True, port=5000)
