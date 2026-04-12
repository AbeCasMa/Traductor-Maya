# MVP Kiosco - Traductor de Fechas Gregorianas a Maya

MVP en Python + PySide6 para una experiencia tipo kiosco de museo.

## Qué hace
- Pantalla completa tipo kiosco
- Entrada de fecha por año, mes y día
- Respuesta visual mientras se escribe
- Validación de fecha
- Conversión a Cuenta Larga, Tzolk'in y Haab
- Reinicio automático por inactividad
- Tecla `Esc` para salir del modo fullscreen durante pruebas

## Requisitos
- Python 3.10+
- Linux o Windows

## Instalación
```bash
python -m venv .venv
source .venv/bin/activate  # En Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
python main.py
```

## Estructura
- `app/core/`: lógica de validación y conversión
- `app/ui/`: interfaz gráfica
- `app/services/`: servicios como reinicio por inactividad

## Notas
- El estilo visual usa placeholders y bloques que luego pueden reemplazarse por glifos finales.
- La lógica de conversión ya está separada para escalar el proyecto.
