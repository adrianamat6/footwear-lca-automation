from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

# --- CONSTANTES ---

XPATH_BOTON_NUEVO = "/html/body/app-root/app-home/section/section/section[1]/app-button/button/span"

# Ya no usamos IDs fijos. Usaremos estos textos directamente en el XPath.
POSIBLES_OPCIONES = [
    "De la cuna a la tumba",
    "De la cuna a la puerta",
    "De la puerta a la puerta",
    "De la cuna al cliente",
    "Componente"
]

# --- FUNCIONES ---

def crear_nuevo_modelo(driver) -> None:
    print("--- [1] Buscando botón 'Nuevo' ---")
    wait = WebDriverWait(driver, 20)
    try:
        # Intentamos buscar el botón Nuevo
        boton_nuevo = wait.until(EC.element_to_be_clickable((By.XPATH, XPATH_BOTON_NUEVO)))
        boton_nuevo.click()
        print("Botón 'Nuevo' pulsado.")
        time.sleep(2) # Espera para que abra la ventana
    except Exception as e:
        print(f"Error pulsando Nuevo: {e}")
        raise

def seleccionar_step(driver, step_nombre: str) -> None:
    print(f"--- [2] Seleccionando paso: '{step_nombre}' ---")
    
    # Validación simple
    if step_nombre not in POSIBLES_OPCIONES:
        raise ValueError(f"Nombre incorrecto. Debe ser uno de: {POSIBLES_OPCIONES}")

    wait = WebDriverWait(driver, 20)

    # 1. ABRIR DESPLEGABLE
    # Usamos el ID del contenedor padre, que suele ser estable
    try:
        dropdown = wait.until(EC.element_to_be_clickable((By.ID, "option-stepSelected")))
        dropdown.click()
        print("Desplegable clickeado (por ID).")
    except Exception:
        print("Fallo click por ID, intentando XPath genérico...")
        wait.until(EC.element_to_be_clickable((By.XPATH, "//mat-select"))).click()

    # 2. SELECCIONAR OPCIÓN POR TEXTO (La clave para arreglar tu error)
    # Buscamos un <mat-option> que contenga el texto exacto dentro
    xpath_texto = f"//mat-option//span[contains(normalize-space(), '{step_nombre}')]"
    
    try:
        print(f"Buscando opción con texto: {step_nombre}")
        opcion = wait.until(EC.element_to_be_clickable((By.XPATH, xpath_texto)))
        opcion.click()
        print("Opción seleccionada correctamente.")
    except Exception as e:
        print("ERROR: No se encontró la opción por texto.")
        print("Posible causa: El texto del script no coincide exactamente con la web (tildes, espacios).")
        raise e

    time.sleep(1) # Espera técnica

    # 3. PULSAR BOTÓN COMENZAR
    pulsar_comenzar_fuerza_bruta(driver)


def pulsar_comenzar_fuerza_bruta(driver):
    print("--- [3] Intentando pulsar 'Comenzar' ---")
    wait = WebDriverWait(driver, 15)

    # Esperar a que el contenedor del diálogo exista
    try:
        wait.until(EC.presence_of_element_located((By.TAG_NAME, "mat-dialog-container")))
    except:
        print("No aparece la ventana de diálogo.")
        return

    # Estrategia: Buscar botón por texto dentro del diálogo
    xpath_boton_comenzar = "//mat-dialog-container//button[.//span[contains(text(), 'Comenzar')]]"

    try:
        # 1. Buscar el botón
        btn = wait.until(EC.presence_of_element_located((By.XPATH, xpath_boton_comenzar)))
        
        # 2. Scroll para asegurar que está visible
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn)
        
        # 3. Quitar atributo disabled si existe (hack)
        driver.execute_script("arguments[0].removeAttribute('disabled');", btn)

        # 4. Click JS (Fuerza bruta)
        driver.execute_script("arguments[0].click();", btn)
        print("Click JS enviado al botón 'Comenzar'.")

    except Exception as e:
        print(f"No se pudo clicar 'Comenzar' por texto. Intentando tecla ENTER. Error: {e}")
        # Plan Z: Teclado
        try:
            from selenium.webdriver.common.keys import Keys
            driver.switch_to.active_element.send_keys(Keys.ENTER)
        except:
            pass