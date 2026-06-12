# Importación de librerías
from webdriver_manager.chrome import ChromeDriverManager
# Descarga automáticamente el driver de Chrome compatible con el navegador
from selenium import webdriver
from selenium.webdriver import Chrome
from selenium.webdriver.chrome.service import Service
# Importa herramienta para controlar el navegador Chrome
import time
# Permite pausar la ejecución con time.sleep()
from selenium.webdriver.common.by import By
# Define la forma de localizar elementos (By.ID, By.NAME, By.XPATH, etc.)
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait as Wait
from selenium.webdriver.support.ui import Select

# Credenciales de prueba para iniciar sesión en el sitio
USER = "admin"
PASSWORD = "1234"


# Función principal
def main():
    # CONFIGURACIÓN DE NAVEGADOR
    # Instala y configura el chromedriver
    service = Service(ChromeDriverManager().install())
    # Crea opciones para el navegador (por ejemplo, el tamaño de la ventana)
    option = webdriver.ChromeOptions()
    option.add_argument("--window-size=1920, 1080")
    # Inicia una instancia del navegador Chrome con el servicio y las opciones
    driver = Chrome(service=service, options=option)
    # Abre la página de inicio de sesión de la tienda de prueba
    driver.get("http://127.0.0.1:5000")
    # Espera 7 segundos para que se vea el proceso
    time.sleep(7)

    # LOGIN
    # Localiza los campos de usuario y contraseña por su ID y envía las credenciales
    driver.find_element(By.NAME, "nombre").send_keys(USER)
    driver.find_element(By.NAME, "password").send_keys(PASSWORD)
    driver.find_element(By.NAME, "login-button").click()
    # Espera 7 segundos para que se vea el proceso
    time.sleep(7)

    # PEDIDOS
    # Añade dos camisetas al carrito usando By.NAME y By.ID
    select = Select(driver.find_element(By.NAME, "plato"))
    select.select_by_index(2)
    driver.find_element(By.NAME, "cantidad").send_keys("2")
    driver.find_element(By.NAME, "pedido-submit").click()
    # Espera 7 segundos para que se vea el proceso
    time.sleep(7)

    # EDITAR PEDIDO
    driver.find_element(By.NAME, "editar-pedido").click()
    # Espera 7 segundos para que se vea el proceso
    time.sleep(7)

    select = Select(driver.find_element(By.NAME, "plato"))
    select.select_by_index(3)
    driver.find_element(By.NAME, "cantidad").send_keys("4")
    driver.find_element(By.NAME, "pedido-submit").click()
    # Espera 7 segundos para que se vea el proceso
    time.sleep(7)

    # ELIMINAR PEDIDO
    driver.find_element(By.NAME, "eliminar-pedido").click()
    alert = Wait(driver, 10).until(EC.alert_is_present())
    alert.accept()
    # Espera 7 segundos para que se vea el proceso
    time.sleep(7)

    #IR A PROVEEDORES
    driver.find_element(By.NAME, "proveedores").click()
    time.sleep(7)

    # AGREGAR PROVEEDOR
    driver.find_element(By.NAME, "nombre_proveedor").send_keys("Proveedor de Prueba")
    time.sleep(7)
    select = Select(driver.find_element(By.NAME, "producto"))
    select.select_by_index(3)
    driver.find_element(By.NAME, "precio").send_keys("8500")
    time.sleep(7)
    driver.find_element(By.NAME, "guardar-proveedor").click()
    time.sleep(7)

    #EDITAR PROVEEDOR
    driver.find_element(By.NAME, "editar-proveedor").click()
    time.sleep(7)
    driver.find_element(By.NAME, "nombre_proveedor").clear()
    driver.find_element(By.NAME, "nombre_proveedor").send_keys("Proveedor Editado")
    time.sleep(7)
    select = Select(driver.find_element(By.NAME, "producto"))
    select.select_by_index(4)
    driver.find_element(By.NAME, "precio_proveedor").clear()
    driver.find_element(By.NAME, "precio_proveedor").send_keys("9000")
    time.sleep(7)
    driver.find_element(By.NAME, "actualizar-proveedor").click()
    time.sleep(7)

    #ELIMINAR PROVEEDOR
    driver.find_element(By.NAME, "eliminar-proveedor").click()
    alert = Wait(driver, 10).until(EC.alert_is_present())
    alert.accept()
    time.sleep(7)

    # Cierra el navegador
    driver.quit()


if __name__ == "__main__":
    main() 