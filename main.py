import os  # <--- NUEVO: Para hablar con el sistema operativo
from dotenv import load_dotenv  # <--- NUEVO: Para leer el archivo .env
from utils import login, crear_nuevo_modelo, seleccionar_step
from utils import rellenar_fechas, subir_imagen_automatico, rellenar_info_basica, rellenar_desplegables_clasificacion, guardar_y_avanzar
import time

# 1. Cargar las variables del archivo .env
load_dotenv() 

# 2. Leer usuario y contraseña (ya no están escritos aquí, los trae del archivo)
usuario = os.getenv("FOOTWEAR_USER")
password = os.getenv("FOOTWEAR_PASS")

# 3. Usar las variables en el login
# Si por algún razón no carga el archivo, esto daría error, así que es seguro.
driver = login(usuario, password)

try:
    # 1. Navegación
    crear_nuevo_modelo(driver)
    seleccionar_step(driver, "De la cuna a la tumba")
    time.sleep(2)

    # 2. Datos numéricos
    rellenar_info_basica(driver, "Modelo Test", "5000", "1000", "250", "300")

    # 3. LOS 4 DESPLEGABLES (CPA, Tipo, Subtipo, Talla)
    rellenar_desplegables_clasificacion(
        driver,
        cpa_texto="15201100: Calzado de cuero",
        tipo_texto="Abierto",
        subtipo_texto="No deportivo, Infantil",
        talla_texto="Unisex: talla EU 39"
    )

    # 4. Fechas y Foto
    rellenar_fechas(driver, "01/01/2024", "31/12/2024")
    # Nota: Asegúrate de que esta ruta sea correcta en tu PC
    ruta_foto = r"C:\Users\Adrián Amat\OneDrive - INESCOP\2. PROYECTOS\2025\Proyecto TRACA\Volcado datos Pikolinos\dev.footwear\utils\inescop_logo.jpg"
    subir_imagen_automatico(driver, ruta_foto)

    guardar_y_avanzar(driver)
    print("Todo completado. Pausa de 10s...")
    
    breakpoint()

finally:
    driver.quit()