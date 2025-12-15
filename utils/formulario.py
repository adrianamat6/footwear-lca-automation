from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
import time
import os

# --- XPATHS FIJOS ---
XPATH_BASE_FECHA_INICIO = '//*[@id="date"]//app-datepicker[1]'
XPATH_BASE_FECHA_FIN    = '//*[@id="date"]//app-datepicker[2]'
XPATH_DROPZONE_VISUAL   = '//*[@id="dropzone"]/div/div/app-img-drop-zone/div'
XPATH_INPUT_FILE        = '//app-img-drop-zone//input[@type="file"]'

# Datos básicos
XPATH_NOMBRE_MODELO     = '//*[@id="footwearname"]//input'
XPATH_PROD_TOTAL        = '//*[@id="footweartotalpairs"]//input'
XPATH_PESO_ZAPATO       = '//*[@id="totalShoeWeight"]//input'
ID_PROD_ESTUDIADA       = 'control-studiedModelProduction'
ID_PESO_EMBALAJE        = 'control-packagingWeight'

# IDs de los desplegables (contenedores padre)
ID_CPA_NACE             = "option-cpaNace"
ID_TIPO_CALZADO         = "option-productType"
ID_SUBTIPO_CALZADO      = "option-productSubType"
ID_TALLA                = "option-size"


# --- FUNCIONES ---

def rellenar_info_basica(driver, nombre: str, total_pares: str, prod_estudiada: str, peso_embalaje: str, peso_zapato: str):
    """
    Rellena los campos de texto básicos del formulario.
    """
    print(f"--- Rellenando datos básicos: {nombre} ---")
    wait = WebDriverWait(driver, 15)

    wait.until(EC.element_to_be_clickable((By.XPATH, XPATH_NOMBRE_MODELO))).send_keys(nombre)
    wait.until(EC.element_to_be_clickable((By.XPATH, XPATH_PROD_TOTAL))).send_keys(total_pares)
    wait.until(EC.element_to_be_clickable((By.ID, ID_PROD_ESTUDIADA))).send_keys(prod_estudiada)
    wait.until(EC.element_to_be_clickable((By.ID, ID_PESO_EMBALAJE))).send_keys(peso_embalaje)
    wait.until(EC.element_to_be_clickable((By.XPATH, XPATH_PESO_ZAPATO))).send_keys(peso_zapato)
    
    print("Datos numéricos completados.")


def rellenar_desplegables_clasificacion(driver, cpa_texto: str, tipo_texto: str, subtipo_texto: str, talla_texto: str):
    """
    Selecciona las opciones de los 4 desplegables buscando por TEXTO.
    """
    print("--- Seleccionando desplegables de clasificación ---")
    
    # 1. CPA / NACE
    _seleccionar_opcion_dropdown(driver, ID_CPA_NACE, cpa_texto)
    
    # 2. Tipo de Calzado (Abierto, Cerrado, Botas)
    _seleccionar_opcion_dropdown(driver, ID_TIPO_CALZADO, tipo_texto)
    
    # Pequeña pausa porque el desplegable de Subtipo cambia según el Tipo elegido
    time.sleep(1) 
    
    # 3. Subtipo
    _seleccionar_opcion_dropdown(driver, ID_SUBTIPO_CALZADO, subtipo_texto)
    
    # 4. Talla
    _seleccionar_opcion_dropdown(driver, ID_TALLA, talla_texto)
    print("Desplegables completados.")


def _seleccionar_opcion_dropdown(driver, id_dropdown, texto_opcion):
    """
    Función auxiliar interna: Abre un dropdown por su ID y busca la opción por TEXTO.
    """
    wait = WebDriverWait(driver, 15)
    print(f"  -> Abriendo dropdown '{id_dropdown}' para seleccionar '{texto_opcion}'...")

    # 1. Abrir dropdown (click en el contenedor principal)
    try:
        dropdown = wait.until(EC.element_to_be_clickable((By.ID, id_dropdown)))
        dropdown.click()
    except Exception:
        # Fallback si el click en el ID falla, buscamos el SVG dentro
        driver.find_element(By.XPATH, f"//*[@id='{id_dropdown}']//svg").click()

    # 2. Buscar opción que contenga el texto (ignorando mayúsculas/espacios extra)
    # El XPath busca un <span> dentro de un <mat-option> que contenga el texto deseado
    xpath_opcion = f"//mat-option//span[contains(text(), '{texto_opcion}')]"
    
    try:
        opcion = wait.until(EC.element_to_be_clickable((By.XPATH, xpath_opcion)))
        opcion.click()
    except Exception as e:
        print(f"ERROR: No encontré la opción '{texto_opcion}' en el desplegable.")
        # Intentamos cerrar el dropdown pulsando Escape para no bloquear el script
        driver.ActionChains(driver).send_keys(Keys.ESCAPE).perform()
        raise e
    
    time.sleep(0.5) # Estabilidad visual


def rellenar_fechas(driver, f_inicio: str, f_fin: str):
    print(f"--- Rellenando fechas: {f_inicio} a {f_fin} ---")
    wait = WebDriverWait(driver, 15)
    
    input_inicio = wait.until(EC.element_to_be_clickable((By.XPATH, XPATH_BASE_FECHA_INICIO + "//input")))
    input_inicio.clear()
    input_inicio.send_keys(f_inicio)
    input_inicio.send_keys(Keys.TAB)

    input_fin = wait.until(EC.element_to_be_clickable((By.XPATH, XPATH_BASE_FECHA_FIN + "//input")))
    input_fin.clear()
    input_fin.send_keys(f_fin)
    input_fin.send_keys(Keys.TAB)


def subir_imagen_automatico(driver, ruta_imagen: str):
    print(f"--- Subiendo imagen: {ruta_imagen} ---")
    if not os.path.exists(ruta_imagen):
        print("ERROR: No encuentro el archivo de imagen en tu PC.")
        return
    try:
        driver.find_element(By.XPATH, XPATH_INPUT_FILE).send_keys(ruta_imagen)
        time.sleep(2)
    except:
        clicar_dropzone(driver)

def clicar_dropzone(driver):
    wait = WebDriverWait(driver, 30)
    wait.until(EC.element_to_be_clickable((By.XPATH, XPATH_DROPZONE_VISUAL))).click()
    
    
    
    
# ... (deja todo lo anterior igual) ...

def guardar_y_avanzar(driver):
    """
    1. Pulsa Guardar.
    2. Espera al diálogo de confirmación y pulsa el botón de confirmar.
    3. Pulsa Siguiente.
    """
    print("--- Iniciando proceso de Guardado y Avance ---")
    wait = WebDriverWait(driver, 15)

    # --- PASO 1: BOTÓN GUARDAR ---
    try:
        # Buscamos por texto "Guardar" para ser más robustos que el XPath absoluto
        # Buscamos un botón que contenga un span con "Guardar"
        xpath_guardar = "//button[.//span[contains(text(), 'Guardar')]]"
        btn_guardar = wait.until(EC.element_to_be_clickable((By.XPATH, xpath_guardar)))
        
        # Click JS por seguridad
        driver.execute_script("arguments[0].click();", btn_guardar)
        print("Click en 'Guardar'.")
    except Exception:
        print("No encontré 'Guardar' por texto, intentando XPath absoluto original...")
        xpath_backup = "/html/body/app-root/app-calculation/section/section/section[3]/div/app-button[1]/button"
        driver.find_element(By.XPATH, xpath_backup).click()

    
    # --- PASO 2: CONFIRMAR DIÁLOGO ---
    print("Esperando ventana de confirmación...")
    try:
        # Esperamos a que aparezca el componente de confirmación (app-modal-confirm)
        # Ignoramos el id="mat-mdc-dialog-1" porque cambia.
        wait.until(EC.presence_of_element_located((By.TAG_NAME, "app-modal-confirm")))
        
        # Buscamos el botón dentro del modal. Normalmente es el botón de acción principal.
        xpath_confirmar = "//app-modal-confirm//button" 
        btn_confirmar = wait.until(EC.element_to_be_clickable((By.XPATH, xpath_confirmar)))
        
        driver.execute_script("arguments[0].click();", btn_confirmar)
        print("Confirmación aceptada.")
        
        # Esperamos a que el diálogo desaparezca para poder pulsar Siguiente
        wait.until(EC.invisibility_of_element_located((By.TAG_NAME, "app-modal-confirm")))

    except Exception as e:
        print(f"Alerta: No salió el diálogo de confirmación o falló el click ({e}).")


    # --- PASO 3: BOTÓN SIGUIENTE ---
    print("Buscando botón 'Siguiente'...")
    try:
        # Buscamos por texto "Siguiente"
        xpath_siguiente = "//button[.//span[contains(text(), 'Siguiente')]]"
        btn_siguiente = wait.until(EC.element_to_be_clickable((By.XPATH, xpath_siguiente)))
        
        driver.execute_script("arguments[0].click();", btn_siguiente)
        print("Click en 'Siguiente'. ¡Cambio de pantalla!")
        
    except Exception:
        print("No encontré 'Siguiente' por texto, intentando XPath absoluto original...")
        xpath_backup_next = "/html/body/app-root/app-calculation/section/section/section[3]/div/app-button[2]/button"
        driver.find_element(By.XPATH, xpath_backup_next).click()