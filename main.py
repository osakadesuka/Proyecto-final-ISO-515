"""
Proyecto Final - ISO-515 Programación Web
Llenado Automático de Formularios con Python y Selenium WebDriver.

Automatiza los 13 controles del formulario DemoQA Practice Form
leyendo los datos desde un archivo JSON.
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Any

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

FORM_URL = "https://demoqa.com/automation-practice-form"
DEFAULT_TIMEOUT = 15


def crear_driver(headless: bool = False) -> webdriver.Chrome:
    """Inicializa el navegador Google Chrome con las opciones configuradas."""
    options = Options()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-notifications")
    if headless:
        options.add_argument("--headless=new")
        options.add_argument("--window-size=1920,1080")
    return webdriver.Chrome(options=options)


def limpiar_anuncios_demoqa(driver: webdriver.Chrome) -> None:
    """Oculta banners y footer flotantes de DemoQA que pueden interceptar clics."""
    driver.execute_script(
        """
        const selectors = ['#fixedban', 'footer', 'iframe[id^="google_ads"]'];
        selectors.forEach(sel => {
            document.querySelectorAll(sel).forEach(el => el.remove());
        });
        """
    )


def scroll_y_clic(driver: webdriver.Chrome, elemento: WebElement) -> None:
    """Desplaza la vista hacia el elemento y hace clic de forma segura."""
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", elemento)
    try:
        elemento.click()
    except Exception:
        driver.execute_script("arguments[0].click();", elemento)


def seleccionar_fecha_nacimiento(
    driver: webdriver.Chrome, wait: WebDriverWait, fecha: dict[str, str]
) -> None:
    """Interactúa con el DatePicker de DemoQA (mes, año y día)."""
    date_input = wait.until(EC.element_to_be_clickable((By.ID, "dateOfBirthInput")))
    scroll_y_clic(driver, date_input)

    select_mes = Select(
        wait.until(EC.visibility_of_element_located((By.CLASS_NAME, "react-datepicker__month-select")))
    )
    select_mes.select_by_visible_text(fecha["mes"])

    select_anio = Select(
        wait.until(EC.visibility_of_element_located((By.CLASS_NAME, "react-datepicker__year-select")))
    )
    select_anio.select_by_visible_text(str(fecha["anio"]))

    dia_formateado = str(int(fecha["dia"])).zfill(2)
    selector_dia = (
        f"//div[contains(@class, 'react-datepicker__day--0{dia_formateado}') "
        "and not(contains(@class, 'react-datepicker__day--outside-month'))]"
    )
    dia_elem = wait.until(EC.element_to_be_clickable((By.XPATH, selector_dia)))
    scroll_y_clic(driver, dia_elem)


def seleccionar_materias(
    driver: webdriver.Chrome, wait: WebDriverWait, materias: list[str]
) -> None:
    """Interactúa con el campo AutoComplete de materias."""
    subjects_input = wait.until(EC.element_to_be_clickable((By.ID, "subjectsInput")))
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", subjects_input)
    for materia in materias:
        subjects_input.send_keys(materia)
        # Esperar brevemente a que aparezca la sugerencia y confirmar con Enter
        wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, ".subjects-auto-complete__menu"))
        )
        subjects_input.send_keys(Keys.ENTER)


def seleccionar_dropdown_react(
    driver: webdriver.Chrome, wait: WebDriverWait, contenedor_id: str, valor: str
) -> None:
    """Selecciona una opción en los DropDown personalizados (Estado y Ciudad)."""
    contenedor = wait.until(EC.element_to_be_clickable((By.ID, contenedor_id)))
    scroll_y_clic(driver, contenedor)
    opcion_xpath = f"//div[@id='{contenedor_id}']//div[text()='{valor}']"
    opcion = wait.until(EC.element_to_be_clickable((By.XPATH, opcion_xpath)))
    scroll_y_clic(driver, opcion)


def llenar_formulario(
    driver: webdriver.Chrome,
    registro: dict[str, Any],
    base_dir: Path,
    pausa: float = 0.3,
) -> dict[str, str]:
    """Completa los 13 elementos del formulario y retorna los valores confirmados."""
    wait = WebDriverWait(driver, DEFAULT_TIMEOUT)
    driver.get(FORM_URL)
    wait.until(EC.visibility_of_element_located((By.ID, "firstName")))
    limpiar_anuncios_demoqa(driver)

    # 1. Nombre (TextBox)
    driver.find_element(By.ID, "firstName").send_keys(registro["nombre"])
    time.sleep(pausa)

    # 2. Apellido (TextBox)
    driver.find_element(By.ID, "lastName").send_keys(registro["apellido"])
    time.sleep(pausa)

    # 3. Correo (Email)
    driver.find_element(By.ID, "userEmail").send_keys(registro["correo"])
    time.sleep(pausa)

    # 4. Género (RadioButton)
    genero_label = wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, f"//label[text()='{registro['genero']}']")
        )
    )
    scroll_y_clic(driver, genero_label)
    time.sleep(pausa)

    # 5. Teléfono (Number)
    driver.find_element(By.ID, "userNumber").send_keys(str(registro["telefono"]))
    time.sleep(pausa)

    # 6. Fecha de nacimiento (DatePicker)
    seleccionar_fecha_nacimiento(driver, wait, registro["fecha_nacimiento"])
    time.sleep(pausa)

    # 7. Materias (AutoComplete)
    seleccionar_materias(driver, wait, registro["materias"])
    time.sleep(pausa)

    # 8. Hobby (CheckBox)
    for hobby in registro["hobbies"]:
        hobby_label = wait.until(
            EC.element_to_be_clickable((By.XPATH, f"//label[text()='{hobby}']"))
        )
        scroll_y_clic(driver, hobby_label)
    time.sleep(pausa)

    # 9. Cargar imagen (Upload File)
    ruta_imagen = (base_dir / registro["imagen"]).resolve()
    if not ruta_imagen.exists():
        raise FileNotFoundError(f"No se encontró la imagen a cargar: {ruta_imagen}")
    driver.find_element(By.ID, "uploadPicture").send_keys(str(ruta_imagen))
    time.sleep(pausa)

    # 10. Dirección (TextArea)
    driver.find_element(By.ID, "currentAddress").send_keys(registro["direccion"])
    time.sleep(pausa)

    # 11. Estado (DropDown)
    seleccionar_dropdown_react(driver, wait, "state", registro["estado"])
    time.sleep(pausa)

    # 12. Ciudad (DropDown)
    seleccionar_dropdown_react(driver, wait, "city", registro["ciudad"])
    time.sleep(pausa)

    # 13. Botón Enviar (Button)
    boton_enviar = wait.until(EC.element_to_be_clickable((By.ID, "submit")))
    scroll_y_clic(driver, boton_enviar)

    # Verificar modal de confirmación
    titulo_modal = wait.until(
        EC.visibility_of_element_located((By.ID, "example-modal-sizes-title-lg"))
    )
    print(f"\n[OK] {titulo_modal.text}")

    resultados: dict[str, str] = {}
    filas = driver.find_elements(By.CSS_SELECTOR, ".table-responsive tbody tr")
    for fila in filas:
        celdas = fila.find_elements(By.TAG_NAME, "td")
        if len(celdas) == 2:
            resultados[celdas[0].text] = celdas[1].text

    return resultados


def cargar_datos(ruta_json: Path) -> list[dict[str, Any]]:
    """Lee la lista de registros desde el archivo JSON."""
    with ruta_json.open("r", encoding="utf-8") as archivo:
        datos = json.load(archivo)
    if not isinstance(datos, list) or not datos:
        raise ValueError("El archivo JSON debe contener una lista con al menos un registro.")
    return datos


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Automatización de formulario DemoQA con Python y Selenium."
    )
    parser.add_argument(
        "--datos",
        type=Path,
        default=Path("datos.json"),
        help="Ruta al archivo JSON con los datos del formulario.",
    )
    parser.add_argument(
        "--headless",
        action="store_true",
        help="Ejecuta Chrome sin ventana visible.",
    )
    parser.add_argument(
        "--espera-final",
        type=float,
        default=4.0,
        help="Segundos para mantener visible el modal de confirmación antes de cerrar.",
    )
    args = parser.parse_args()

    base_dir = Path(__file__).resolve().parent
    ruta_datos = args.datos if args.datos.is_absolute() else base_dir / args.datos
    registros = cargar_datos(ruta_datos)

    evidencias_dir = base_dir / "evidencias"
    evidencias_dir.mkdir(exist_ok=True)

    driver = crear_driver(headless=args.headless)
    try:
        for idx, registro in enumerate(registros, start=1):
            print(f"Procesando registro {idx}/{len(registros)}: {registro['nombre']} {registro['apellido']}")
            resultados = llenar_formulario(driver, registro, base_dir)
            for campo, valor in resultados.items():
                print(f"  - {campo}: {valor}")

            captura_path = evidencias_dir / f"confirmacion_{idx}.png"
            driver.save_screenshot(str(captura_path))
            print(f"Captura guardada en: {captura_path}")

            if not args.headless and args.espera_final > 0:
                time.sleep(args.espera_final)
    finally:
        driver.quit()


if __name__ == "__main__":
    main()
