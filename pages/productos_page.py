"""Page Objects para el listado y el formulario de productos (CRUD)."""
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class ProductosPage:
    URL_PATH = "/"

    def __init__(self, driver, base_url):
        self.driver = driver
        self.base_url = base_url

    def abrir(self):
        self.driver.get(self.base_url + self.URL_PATH)
        self._esperar_carga()
        return self

    def _esperar_carga(self):
        """Espera a que la página del listado termine de renderizar: la
        tabla con al menos una fila, el mensaje de 'sin productos', o la
        pantalla de login (si el servidor redirigió por falta de sesión).
        Evita leer el DOM a mitad de una navegación o recarga."""
        WebDriverWait(self.driver, 6).until(
            EC.any_of(
                EC.presence_of_element_located((By.CLASS_NAME, "fila-producto")),
                EC.presence_of_element_located((By.ID, "vacio")),
                EC.presence_of_element_located((By.ID, "btn-login")),
            )
        )

    def ir_a_nuevo(self):
        self.driver.find_element(By.ID, "lnk-nuevo").click()
        return FormularioProductoPage(self.driver, self.base_url)

    def filas(self):
        self._esperar_carga()
        return self.driver.find_elements(By.CLASS_NAME, "fila-producto")

    def existe_producto(self, nombre):
        return any(nombre in f.text for f in self.filas())

    def editar_producto(self, nombre):
        for f in self.filas():
            if nombre in f.text:
                f.find_element(By.CLASS_NAME, "editar").click()
                return FormularioProductoPage(self.driver, self.base_url)
        raise AssertionError(f"No se encontró el producto '{nombre}'")

    def eliminar_producto(self, nombre):
        for f in self.filas():
            if nombre in f.text:
                f.find_element(By.CLASS_NAME, "eliminar").click()
                # Espera a que termine la redirección tras eliminar, para
                # evitar leer la tabla a mitad de la recarga de la página.
                WebDriverWait(self.driver, 6).until(
                    EC.presence_of_element_located((By.ID, "mensaje")))
                return self
        raise AssertionError(f"No se encontró el producto '{nombre}'")

    def mensaje(self):
        WebDriverWait(self.driver, 5).until(
            EC.presence_of_element_located((By.ID, "mensaje")))
        return self.driver.find_element(By.ID, "mensaje").text


class FormularioProductoPage:
    def __init__(self, driver, base_url):
        self.driver = driver
        self.base_url = base_url

    def completar(self, nombre=None, precio=None, stock=None):
        if nombre is not None:
            campo = self.driver.find_element(By.ID, "nombre")
            campo.clear()
            campo.send_keys(nombre)
        if precio is not None:
            campo = self.driver.find_element(By.ID, "precio")
            campo.clear()
            campo.send_keys(str(precio))
        if stock is not None:
            campo = self.driver.find_element(By.ID, "stock")
            campo.clear()
            campo.send_keys(str(stock))
        return self

    def guardar(self):
        self.driver.find_element(By.ID, "btn-guardar").click()
        return self

    def mensaje_error(self):
        els = self.driver.find_elements(By.ID, "mensaje")
        return els[0].text if els else None
