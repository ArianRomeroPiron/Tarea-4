"""Page Object para la pantalla de login."""
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class LoginPage:
    URL_PATH = "/login"

    def __init__(self, driver, base_url):
        self.driver = driver
        self.base_url = base_url

    def abrir(self):
        self.driver.get(self.base_url + self.URL_PATH)
        return self

    def iniciar_sesion(self, usuario, clave):
        self.driver.find_element(By.ID, "username").clear()
        self.driver.find_element(By.ID, "username").send_keys(usuario)
        self.driver.find_element(By.ID, "password").clear()
        self.driver.find_element(By.ID, "password").send_keys(clave)
        self.driver.find_element(By.ID, "btn-login").click()
        # Espera a que el navegador termine la redirección tras el login
        # (lista de productos si fue válido, o mensaje de error si no),
        # evitando una condición de carrera si el paso siguiente navega
        # de inmediato a otra URL.
        WebDriverWait(self.driver, 5).until(
            EC.any_of(
                EC.presence_of_element_located((By.ID, "lnk-nuevo")),
                EC.presence_of_element_located((By.ID, "mensaje")),
            )
        )
        return self

    def mensaje_error(self):
        els = self.driver.find_elements(By.ID, "mensaje")
        return els[0].text if els else None
