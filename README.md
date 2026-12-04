# Proyecto Final ISO-515 — Llenado Automático de Formularios con Python y Selenium

Aplicación en Python que automatiza el llenado y envío del formulario **DemoQA Practice Form** (`https://demoqa.com/automation-practice-form`) utilizando **Selenium WebDriver** y datos externos en formato JSON.

## Elementos Automatizados (13 controles)

| No. | Elemento | Tipo de Control |
| --- | --- | --- |
| 1 | Nombre | TextBox |
| 2 | Apellido | TextBox |
| 3 | Correo | Email |
| 4 | Género | RadioButton |
| 5 | Teléfono | Number |
| 6 | Fecha de nacimiento | DatePicker |
| 7 | Materias | AutoComplete |
| 8 | Hobby | CheckBox |
| 9 | Cargar imagen | Upload File |
| 10 | Dirección | TextArea |
| 11 | Estado | DropDown |
| 12 | Ciudad | DropDown |
| 13 | Botón Enviar | Button |

## Estructura del Proyecto

- `main.py`: Script principal de automatización con Selenium WebDriver.
- `datos.json`: Datos de entrada para uno o varios registros.
- `assets/perfil.png`: Imagen de prueba para el control Upload File.
- `evidencias/`: Capturas de pantalla generadas tras enviar el formulario.
- `requirements.txt`: Dependencias del proyecto.

## Ejecución

```powershell
# Activar entorno virtual
.\.venv\Scripts\Activate.ps1

# Ejecutar automatización (abre Google Chrome)
python main.py

# Ejecutar en modo headless (sin ventana visible)
python main.py --headless
```
