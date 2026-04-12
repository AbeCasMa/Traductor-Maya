from __future__ import annotations

import copy
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


CONTENT_FILES = {
    "config": "config.json",
    "labels": "labels.json",
    "interpretations": "interpretations.json",
    "calendar_modes": "calendar_modes.json",
    "glyph_manifest": "glyph_manifest.json",
}

SUPPORTED_GLYPH_MODES = {"placeholder", "real_glyphs"}

DEFAULT_CONTENT: dict[str, dict[str, Any]] = {
    "config": {
        "app": {
            "title": "Traductor de fechas gregorianas a maya",
            "museum_name": "Museo de Historia Mexicana",
        },
        "kiosk": {
            "fullscreen": True,
            "inactivity_ms": 30000,
            "exit_shortcut": "Esc",
        },
        "glyph_mode": "placeholder",
    },
    "labels": {
        "app": {
            "main_title": "Traductor de fechas gregorianas a maya",
            "museum_name": "Museo de Historia Mexicana",
            "intro_text": "MVP interactivo para captura de fecha y visualización progresiva",
            "tip_text": (
                "Flujo demo: escribe año, mes y día. Cada bloque responde visualmente "
                "y al final se muestra el resultado maya."
            ),
            "footer_text": "Presiona Esc para salir del modo pantalla completa durante pruebas.",
        },
        "date_input": {
            "title": "Ingresa una fecha",
            "intro_text": "Captura año, mes y día para revelar su equivalencia en calendario maya",
            "year_label": "Año",
            "month_label": "Mes",
            "day_label": "Día",
            "year_placeholder": "2026",
            "month_placeholder": "03",
            "day_placeholder": "27",
        },
        "actions": {
            "convert": "Convertir",
            "clear": "Limpiar",
        },
        "result": {
            "title": "Resultado",
            "empty": "Completa la fecha para ver el resultado.",
            "year_captured": "Año capturado. La interfaz ya está construyendo la representación.",
            "month_captured": "Mes capturado. Falta el día para revelar el resultado final.",
            "date_complete": "Fecha completa. Procesando equivalencia maya...",
            "success": "Equivalencia maya calculada correctamente.",
            "long_count_label": "Cuenta Larga",
            "tzolkin_label": "Tzolk'in",
            "haab_label": "Haab",
        },
        "errors": {
            "missing_parts": "Completa año, mes y día.",
            "invalid_number": "La fecha debe contener solo números.",
            "month_out_of_range": "El mes debe estar entre 1 y 12.",
            "day_less_than_one": "El día debe ser mayor a 0.",
            "invalid_gregorian_date": "La fecha gregoriana no es válida.",
            "before_long_count": (
                "La fecha es anterior al inicio de la cuenta larga maya con esta correlación."
            ),
            "content_load": "No se pudo cargar todo el contenido configurable. Se usarán textos base.",
        },
    },
    "interpretations": {
        "default": {
            "title": "Interpretación pendiente",
            "body": "Este espacio queda preparado para integrar textos curatoriales por fecha o por calendario.",
        },
    },
    "calendar_modes": {
        "default_mode": "long_count_tzolkin_haab",
        "modes": {
            "long_count_tzolkin_haab": {
                "enabled": True,
                "result_fields": ["long_count", "tzolkin", "haab"],
            },
        },
    },
    "glyph_manifest": {
        "mode": "placeholder",
        "modes": {
            "placeholder": {
                "symbols": {
                    "inactive": "◌",
                    "active": "◔",
                    "year_done": "◉",
                    "month_done": "▣",
                    "day_done": "✦",
                },
                "cards": {
                    "year": {
                        "title": "Año",
                        "helper": "El primer bloque se activa al completar el año",
                    },
                    "month": {
                        "title": "Mes",
                        "helper": "El segundo bloque se activa al capturar el mes",
                    },
                    "day": {
                        "title": "Día",
                        "helper": "El tercer bloque se activa al capturar el día",
                    },
                },
            },
            "real_glyphs": {
                "enabled": False,
                "asset_root": "content/glyphs",
                "symbols": {},
                "cards": {},
            },
        },
    },
}


@dataclass(frozen=True)
class ContentBundle:
    config: dict[str, Any]
    labels: dict[str, Any]
    interpretations: dict[str, Any]
    calendar_modes: dict[str, Any]
    glyph_manifest: dict[str, Any]
    errors: list[str] = field(default_factory=list)


class ContentLoadError(RuntimeError):
    pass


def get_project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def get_default_content() -> ContentBundle:
    content = copy.deepcopy(DEFAULT_CONTENT)
    return ContentBundle(
        config=content["config"],
        labels=content["labels"],
        interpretations=content["interpretations"],
        calendar_modes=content["calendar_modes"],
        glyph_manifest=content["glyph_manifest"],
    )


def load_content(content_dir: Path | None = None, strict: bool = False) -> ContentBundle:
    base_dir = content_dir or get_project_root() / "content"
    content = copy.deepcopy(DEFAULT_CONTENT)
    errors: list[str] = []

    for key, filename in CONTENT_FILES.items():
        path = base_dir / filename
        try:
            content[key] = _load_json_object(path)
        except ContentLoadError as error:
            if strict:
                raise
            errors.append(str(error))

    return ContentBundle(
        config=content["config"],
        labels=content["labels"],
        interpretations=content["interpretations"],
        calendar_modes=content["calendar_modes"],
        glyph_manifest=content["glyph_manifest"],
        errors=errors,
    )


def resolve_glyph_mode(config: dict[str, Any], glyph_manifest: dict[str, Any]) -> str:
    configured_mode = config.get("glyph_mode") or glyph_manifest.get("mode") or "placeholder"
    if not isinstance(configured_mode, str):
        return "placeholder"
    if configured_mode not in SUPPORTED_GLYPH_MODES:
        return "placeholder"
    if configured_mode == "real_glyphs":
        real_glyphs = glyph_manifest.get("modes", {}).get("real_glyphs", {})
        if not real_glyphs.get("enabled", False):
            return "placeholder"
    return configured_mode


def get_glyph_mode_content(glyph_manifest: dict[str, Any], mode: str) -> dict[str, Any]:
    modes = glyph_manifest.get("modes", {})
    if not isinstance(modes, dict):
        modes = {}
    placeholder = copy.deepcopy(DEFAULT_CONTENT["glyph_manifest"]["modes"]["placeholder"])
    mode_content = modes.get(mode, {})
    if not isinstance(mode_content, dict):
        mode_content = {}

    if mode != "placeholder":
        # Real glyph rendering is intentionally not implemented in the MVP yet.
        return placeholder
    return _deep_merge(placeholder, mode_content)


def get_text(labels: dict[str, Any], section: str, key: str) -> str:
    fallback = DEFAULT_CONTENT["labels"].get(section, {}).get(key, "")
    value = labels.get(section, {}).get(key, fallback)
    return value if isinstance(value, str) else fallback


def get_error_message(labels: dict[str, Any], key: str) -> str:
    fallback = DEFAULT_CONTENT["labels"]["errors"].get(key, key)
    value = labels.get("errors", {}).get(key, fallback)
    return value if isinstance(value, str) else fallback


def _load_json_object(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise ContentLoadError(f"Falta el archivo de contenido: {path}")
    try:
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except json.JSONDecodeError as error:
        raise ContentLoadError(f"JSON inválido en {path}: {error}") from error
    except OSError as error:
        raise ContentLoadError(f"No se pudo leer {path}: {error}") from error

    if not isinstance(data, dict):
        raise ContentLoadError(f"El archivo debe contener un objeto JSON: {path}")
    return data


def _deep_merge(defaults: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    merged = copy.deepcopy(defaults)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = _deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged
