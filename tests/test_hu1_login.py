"""
HU-01: Inicio de sesión
Como usuario administrador quiero iniciar sesión con usuario y contraseña
para acceder al módulo de inventario.

Criterios de aceptación:
 - Con credenciales correctas, el sistema redirige a la lista de productos.
Criterios de rechazo:
 - Con credenciales incorrectas o campos vacíos, el sistema muestra un error
   y permanece en la pantalla de login.
"""
from pages.login_page import LoginPage


def test_hu1_login_camino_feliz(driver, base_url):
    """Camino feliz: credenciales válidas permiten iniciar sesión."""
    login = LoginPage(driver, base_url).abrir()
    login.iniciar_sesion("admin", "admin123")
    assert "/login" not in driver.current_url
    assert driver.find_elements(by="id", value="lnk-nuevo")


def test_hu1_login_prueba_negativa(driver, base_url):
    """Prueba negativa: contraseña incorrecta no permite el acceso."""
    login = LoginPage(driver, base_url).abrir()
    login.iniciar_sesion("admin", "clave_incorrecta")
    assert "/login" in driver.current_url
    assert "incorrectos" in login.mensaje_error()


def test_hu1_login_prueba_limites(driver, base_url):
    """Prueba de límites: usuario y contraseña vacíos no deben autenticar."""
    login = LoginPage(driver, base_url).abrir()
    login.iniciar_sesion("", "")
    assert "/login" in driver.current_url
    assert "incorrectos" in login.mensaje_error()
