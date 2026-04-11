# Proyecto: Kiosco de traducción de fechas gregorianas a maya

## Objetivo
Aplicación local en Python para museo, fullscreen, que permita capturar una fecha gregoriana y mostrar una representación visual progresiva, seguida del resultado final en calendario maya.

## Stack obligatorio
- Python 3.10+
- PySide6
- App local, sin backend en esta fase

## Reglas
1. No mezclar UI con lógica de negocio.
2. La validación y conversión viven en `app/core/`.
3. La UI solo consume funciones públicas del core.
4. Preparar la estructura para reemplazar placeholders por glifos reales.
5. No agregar dependencias web para el MVP.
