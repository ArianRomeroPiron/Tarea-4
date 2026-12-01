"""Configuración común de pytest: levanta la app Flask y el WebDriver,
y toma una captura de pantalla automática por cada escenario de prueba."""
import os
import socket
import sqlite3
import sys
import threading
import time

import pytest
from chromedriver_py import binary_path as CHROMEDRIVER_PATH
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from app.app import crear_app  # noqa: E402

CAPTURAS_DIR = os.path.join(os.path.dirname(__file__), "..", "reporte", "capturas")
os.makedirs(CAPTURAS_DIR, exist_ok=True)

DB_PATH = os.path.join(os.path.dirname(__file__), "test_inventario.db")


def _puerto_libre():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(("127.0.0.1", 0))
    puerto = s.getsockname()[1]
    s.close()
    return puerto


@pytest.fixture(scope="session")
def base_url():
    puerto = _puerto_libre()
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    app = crear_app(db_path=DB_PATH)

    hilo = threading.Thread(
        target=lambda: app.run(port=puerto, use_reloader=False, threaded=True),
        daemon=True)
    hilo.start()
    time.sleep(1.2)
    yield f"http://127.0.0.1:{puerto}"


@pytest.fixture(autouse=True)
def base_de_datos_limpia(base_url):
    """Vacía la tabla de productos antes de cada prueba para que cada
    escenario quede aislado, sin reiniciar el servidor Flask."""
    con = sqlite3.connect(DB_PATH)
    con.execute("DELETE FROM productos")
    con.commit()
    con.close()
    yield


@pytest.fixture
def driver():
    opciones = Options()
    opciones.add_argument("--headless=new")
    opciones.add_argument("--no-sandbox")
    opciones.add_argument("--disable-dev-shm-usage")
    opciones.add_argument("--window-size=1280,900")
    servicio = Service(executable_path=CHROMEDRIVER_PATH)
    drv = webdriver.Chrome(service=servicio, options=opciones)
    drv.implicitly_wait(3)
    yield drv
    drv.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Toma una captura automática al finalizar cada prueba (pase o falle)."""
    outcome = yield
    reporte = outcome.get_result()
    if reporte.when == "call":
        drv = item.funcargs.get("driver")
        if drv is not None:
            nombre = item.name.replace("[", "_").replace("]", "_")
            ruta = os.path.join(CAPTURAS_DIR, f"{nombre}.png")
            try:
                drv.save_screenshot(ruta)
            except Exception:
                pass
