"""
HU-04: Actualizar producto
Como usuario autenticado quiero editar los datos de un producto existente
para mantener el inventario actualizado.

Criterios de aceptación:
 - Con datos válidos, el producto se actualiza y los cambios se reflejan
   en el listado.
Criterios de rechazo:
 - Con stock negativo, el sistema no guarda el cambio y muestra un error.
"""
from pages.login_page import LoginPage
from pages.productos_page import ProductosPage


def _login_y_crear(driver, base_url, nombre="Silla de oficina", precio="3200", stock="8"):
    LoginPage(driver, base_url).abrir().iniciar_sesion("admin", "admin123")
    productos = ProductosPage(driver, base_url).abrir()
    formulario = productos.ir_a_nuevo()
    formulario.completar(nombre=nombre, precio=precio, stock=stock)
    formulario.guardar()
    return nombre


def test_hu4_editar_camino_feliz(driver, base_url):
    """Camino feliz: editar el stock de un producto existente."""
    nombre = _login_y_crear(driver, base_url)
    productos = ProductosPage(driver, base_url).abrir()
    formulario = productos.editar_producto(nombre)
    formulario.completar(stock="50")
    formulario.guardar()
    productos = ProductosPage(driver, base_url)
    assert "actualizado" in productos.mensaje().lower()
    filas = [f.text for f in productos.filas()]
    assert any("50" in texto and nombre in texto for texto in filas)


def test_hu4_editar_prueba_negativa(driver, base_url):
    """Prueba negativa: stock negativo no debe guardarse."""
    nombre = _login_y_crear(driver, base_url)
    productos = ProductosPage(driver, base_url).abrir()
    formulario = productos.editar_producto(nombre)
    formulario.completar(stock="-5")
    formulario.guardar()
    assert "stock" in formulario.mensaje_error().lower()


def test_hu4_editar_prueba_limites(driver, base_url):
    """Prueba de límites: el stock máximo permitido (10000) sí se acepta,
    pero 10001 (un paso fuera del límite) debe rechazarse."""
    nombre = _login_y_crear(driver, base_url)
    productos = ProductosPage(driver, base_url).abrir()
    formulario = productos.editar_producto(nombre)
    formulario.completar(stock="10001")
    formulario.guardar()
    assert "stock" in formulario.mensaje_error().lower()

    formulario.completar(stock="10000")
    formulario.guardar()
    productos = ProductosPage(driver, base_url)
    assert "actualizado" in productos.mensaje().lower()
