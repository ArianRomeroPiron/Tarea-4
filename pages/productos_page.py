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
        return self

    def ir_a_nuevo(self):
        self.driver.find_element(By.ID, "lnk-nuevo").click()
        return FormularioProductoPage(self.driver, self.base_url)

    def filas(self):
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
