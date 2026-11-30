"""
HU-05: Eliminar producto
Como usuario autenticado quiero eliminar un producto del inventario
para quitar artículos descontinuados.

Criterios de aceptación:
 - Al eliminar un producto existente, desaparece del listado y se muestra
   un mensaje de confirmación.
Criterios de rechazo:
 - Intentar eliminar un producto con un ID que no existe (vía URL directa)
   debe devolver un error controlado (404), no un error de servidor.
"""
from pages.login_page import LoginPage
from pages.productos_page import ProductosPage


def _login_y_crear(driver, base_url, nombre="Lámpara de escritorio"):
    LoginPage(driver, base_url).abrir().iniciar_sesion("admin", "admin123")
    productos = ProductosPage(driver, base_url).abrir()
    formulario = productos.ir_a_nuevo()
    formulario.completar(nombre=nombre, precio="950", stock="12")
    formulario.guardar()
    return nombre


def test_hu5_eliminar_camino_feliz(driver, base_url):
    """Camino feliz: eliminar un producto existente lo quita del listado."""
    nombre = _login_y_crear(driver, base_url)
    productos = ProductosPage(driver, base_url).abrir()
    productos.eliminar_producto(nombre)
    productos = ProductosPage(driver, base_url)
    assert "eliminado" in productos.mensaje().lower()
    assert not productos.existe_producto(nombre)


def test_hu5_eliminar_prueba_negativa(driver, base_url):
    """Prueba negativa: acceder a un producto con un ID que no existe
    debe mostrar 'no encontrado', nunca un error de servidor (500)."""
    LoginPage(driver, base_url).abrir().iniciar_sesion("admin", "admin123")
    driver.get(base_url + "/productos/999999/editar")
    cuerpo = driver.page_source.lower()
    assert "no encontrado" in cuerpo
    assert "internal server error" not in cuerpo


def test_hu5_eliminar_prueba_limites(driver, base_url):
    """Prueba de límites: eliminar el único producto deja la lista vacía
    y muestra el mensaje de 'sin productos'."""
    nombre = _login_y_crear(driver, base_url)
    productos = ProductosPage(driver, base_url).abrir()
    productos.eliminar_producto(nombre)
    productos = ProductosPage(driver, base_url).abrir()
    assert driver.find_elements(by="id", value="vacio")
