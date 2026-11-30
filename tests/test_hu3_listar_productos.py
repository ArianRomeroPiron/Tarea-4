"""
HU-03: Listar productos
Como usuario autenticado quiero ver la lista de productos registrados
para conocer el estado del inventario.

Criterios de aceptación:
 - Al entrar al listado con productos registrados, se muestran todos en la tabla.
Criterios de rechazo:
 - Un usuario no autenticado no debe poder ver el listado (se redirige a login).
"""
from pages.login_page import LoginPage
from pages.productos_page import ProductosPage


def _login(driver, base_url):
    LoginPage(driver, base_url).abrir().iniciar_sesion("admin", "admin123")


def test_hu3_listar_camino_feliz(driver, base_url):
    """Camino feliz: un usuario autenticado ve los productos creados."""
    _login(driver, base_url)
    productos = ProductosPage(driver, base_url).abrir()
    formulario = productos.ir_a_nuevo()
    formulario.completar(nombre="Monitor 24\"", precio="8500", stock="10")
    formulario.guardar()
    productos = ProductosPage(driver, base_url).abrir()
    assert productos.existe_producto("Monitor 24")


def test_hu3_listar_prueba_negativa(driver, base_url):
    """Prueba negativa: sin sesión iniciada, se redirige a login."""
    ProductosPage(driver, base_url).abrir()
    assert "/login" in driver.current_url


def test_hu3_listar_prueba_limites(driver, base_url):
    """Prueba de límites: listado vacío (0 productos) muestra el mensaje
    de 'sin productos' en vez de fallar."""
    _login(driver, base_url)
    productos = ProductosPage(driver, base_url).abrir()
    assert driver.find_elements(by="id", value="vacio")
