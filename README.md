# Traductor Maya

Aplicación local de escritorio para kiosco museográfico que traduce una fecha gregoriana a una representación del calendario maya. El flujo permite capturar año, mes y día, validar la fecha, mostrar una visualización progresiva de símbolos y presentar el resultado final en Cuenta Larga, Tzolk'in y Haab.

El proyecto está construido en Python con PySide6 y está preparado para ejecutarse en pantalla completa, sin backend ni dependencias web en esta fase del MVP.

## Características principales

- Captura de fecha gregoriana por año, mes y día.
- Validación de fechas completas y parciales.
- Conversión a Cuenta Larga, Tzolk'in y Haab.
- Interfaz local tipo kiosco en pantalla completa.
- Modo de ventana para pruebas con `--windowed` o `--dev`.
- Reinicio automático por inactividad.
- Selector de idioma con contenido en español e inglés.
- Sistema de assets preparado para reemplazar placeholders por glifos reales.

## Requisitos mínimos

- Python 3.10 o superior.
- Sistema operativo Linux o Windows.
- Entorno gráfico disponible para ejecutar aplicaciones Qt/PySide6.
- `pip` para instalar dependencias desde `requirements.txt`.

## Estructura relevante

- `main.py`: punto de entrada de la aplicación.
- `app/core/`: validación, carga de contenido y conversión de calendario.
- `app/ui/`: componentes de interfaz PySide6.
- `app/services/`: servicios auxiliares, como reinicio por inactividad.
- `content/`: configuración editable, labels y manifiesto de glifos.
- `app/assets/glyphs/`: carpeta preparada para los assets visuales de glifos.
- `app/assets/backgrounds/`: fondos visuales usados por la aplicación.

## Glifos y assets visuales

Los glifos se configuran desde `content/glyph_manifest.json`. Este archivo define:

- `base_path`: ruta base de los assets, actualmente `app/assets/glyphs`.
- `numerals`: imágenes esperadas para numerales mayas del 0 al 19.
- `tzolkin_signs`: imágenes esperadas para signos Tzolk'in.
- `haab_months`: imágenes esperadas para meses Haab.
- `fallbacks`: símbolos o imágenes alternativas cuando un asset aún no existe.

La aplicación puede funcionar aunque falten glifos reales, porque usa fallbacks textuales o placeholders. Para integrar assets finales, coloca los archivos en las subcarpetas correspondientes de `app/assets/glyphs/` y actualiza las rutas en `content/glyph_manifest.json` si es necesario.

## Instalación desde código fuente

Clona o copia el repositorio en el equipo donde se ejecutará el kiosco y crea un entorno virtual antes de instalar dependencias.

### Linux

```bash
cd Traductor_Maya
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt
```

### Windows

En PowerShell:

```powershell
cd Traductor_Maya
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Si PowerShell bloquea la activación del entorno virtual, ejecuta la terminal con una política de ejecución compatible para la sesión actual:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process
```

Después vuelve a activar el entorno virtual.

## Ejecución

Con el entorno virtual activo, inicia la aplicación desde la raíz del proyecto.

### Linux

```bash
python3 main.py
```

### Windows

```powershell
python main.py
```

Por configuración, la aplicación inicia en pantalla completa si `content/config.json` mantiene `"fullscreen": true`. Para pruebas de desarrollo puede ejecutarse en modo ventana:

```bash
python3 main.py --windowed
```

En Windows:

```powershell
python main.py --windowed
```

Durante pruebas, la tecla `Esc` cierra la ventana.

## Configuración

Los valores principales se editan en `content/config.json`:

- `app.title`: título de la aplicación.
- `app.museum_name`: nombre mostrado en la interfaz.
- `app.default_language`: idioma inicial.
- `app.fullscreen`: ejecución en pantalla completa.
- `app.inactivity_ms`: tiempo de inactividad antes de reiniciar la experiencia.
- `glyphs.manifest`: ruta del manifiesto de glifos.
- `assets.background`: fondo visual de la interfaz.

## Dependencias

Las dependencias externas se declaran en `requirements.txt`. Actualmente el proyecto solo requiere PySide6; los demás imports pertenecen a la biblioteca estándar de Python o a módulos internos del proyecto.
