"""
HU-02: Crear producto
Como usuario autenticado quiero registrar un nuevo producto con nombre,
precio y stock para llevar el control del inventario.

Criterios de aceptación:
 - Con datos válidos, el producto se crea y aparece en el listado.
Criterios de rechazo:
 - Con precio no numérico o nombre vacío, el sistema no crea el producto
   y muestra un mensaje de error.
 - Con precio o stock fuera del rango permitido, el sistema rechaza el dato.
"""
from pages.login_page import LoginPage
from pages.productos_page import ProductosPage


def _login(driver, base_url):
    LoginPage(driver, base_url).abrir().iniciar_sesion("admin", "admin123")


def test_hu2_crear_producto_camino_feliz(driver, base_url):
    """Camino feliz: crear un producto con datos válidos."""
    _login(driver, base_url)
    productos = ProductosPage(driver, base_url).abrir()
    formulario = productos.ir_a_nuevo()
    formulario.completar(nombre="Teclado mecánico", precio="1500", stock="20")
    formulario.guardar()
    productos = ProductosPage(driver, base_url)
    assert "creado" in productos.mensaje().lower()
    assert productos.existe_producto("Teclado mecánico")


def test_hu2_crear_producto_prueba_negativa(driver, base_url):
    """Prueba negativa: precio no numérico no debe crear el producto."""
    _login(driver, base_url)
    productos = ProductosPage(driver, base_url).abrir()
    formulario = productos.ir_a_nuevo()
    formulario.completar(nombre="Mouse inválido", precio="abc", stock="5")
    formulario.guardar()
    assert "número" in formulario.mensaje_error().lower()
    assert not ProductosPage(driver, base_url).abrir().existe_producto("Mouse inválido")


def test_hu2_crear_producto_prueba_limites(driver, base_url):
    """Prueba de límites: precio de 0.01 (mínimo válido) sí se acepta,
    pero 0 (fuera del rango permitido) debe rechazarse."""
    _login(driver, base_url)
    productos = ProductosPage(driver, base_url).abrir()
    formulario = productos.ir_a_nuevo()
    formulario.completar(nombre="Producto límite inválido", precio="0", stock="5")
    formulario.guardar()
    assert "precio" in formulario.mensaje_error().lower()

    formulario.completar(nombre="Producto límite válido", precio="0.01", stock="0")
    formulario.guardar()
    productos = ProductosPage(driver, base_url)
    assert productos.existe_producto("Producto límite válido")
