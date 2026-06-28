import json
from pathlib import Path
from typing import Any

from app.core.maya_converter import HAAB_MONTHS, TZOLKIN_NAMES


PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONTENT_DIR = PROJECT_ROOT / "content"
DEFAULT_LANGUAGE = "es"
IMAGE_SUFFIXES = {".bmp", ".gif", ".jpeg", ".jpg", ".png", ".svg", ".webp"}

# Fallbacks de último recurso. El manifest puede apuntar a imágenes; si faltan,
# estos símbolos mantienen visible la experiencia.
DEFAULT_GLYPH_FALLBACKS: dict[str, Any] = {
    "pending": {"text": "◌", "image": "placeholders/pending.png"},
    "numerals": {
        "dot": "•",
        "bar": "━━━━",
        "shell": "◎",
        "default": "◎",
    },
    "tzolkin_signs": {
        "default": {"text": "✦", "image": "placeholders/tzolkin.png"},
    },
    "haab_months": {
        "default": {"text": "▣", "image": "placeholders/haab.png"},
    },
}


def _read_json(path: Path) -> dict[str, Any]:
    """Lee JSON de contenido y descarta formatos inesperados."""

    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)
    return data if isinstance(data, dict) else {}


def load_config() -> dict[str, Any]:
    """Carga la configuración editable de la aplicación."""

    return _read_json(CONTENT_DIR / "config.json")


def available_languages() -> dict[str, str]:
    """Idiomas disponibles en el selector de la UI."""

    return {"es": "Español", "en": "English"}


def normalize_language(language: str | None) -> str:
    """Evita que un código de idioma no soportado rompa la carga de labels."""

    languages = available_languages()
    if language in languages:
        return language
    return DEFAULT_LANGUAGE


def get_default_language(config: dict[str, Any] | None = None) -> str:
    config = config or load_config()
    language = config.get("app", {}).get("default_language", DEFAULT_LANGUAGE)
    return normalize_language(language)


def load_labels(language: str | None = None) -> dict[str, str]:
    """Carga textos localizados y completa faltantes con español."""

    resolved_language = normalize_language(language)
    labels = _read_json(CONTENT_DIR / f"labels_{resolved_language}.json")
    if resolved_language != DEFAULT_LANGUAGE:
        fallback = _read_json(CONTENT_DIR / f"labels_{DEFAULT_LANGUAGE}.json")
        fallback.update(labels)
        labels = fallback
    return {str(key): str(value) for key, value in labels.items()}


def get_asset_path(config: dict[str, Any], key: str) -> Path:
    """Resuelve assets generales declarados en config.json."""

    relative_path = config.get("assets", {}).get(key, "")
    return PROJECT_ROOT / relative_path


def _maya_numeral_text(value: int, symbols: dict[str, str]) -> str:
    """Genera un numeral maya textual cuando no hay imagen disponible."""

    if value <= 0:
        return symbols.get("shell", "◎")

    dot = symbols.get("dot", "•")
    bar = symbols.get("bar", "━━━━")
    dots = value % 5
    bars = value // 5

    rows: list[str] = []
    if dots:
        rows.append(" ".join(dot for _ in range(dots)))
    rows.extend(bar for _ in range(bars))
    return "\n".join(rows)


def _default_manifest() -> dict[str, Any]:
    """Manifest mínimo usado si el archivo configurable no existe."""

    return {
        "mode": "assets",
        "base_path": "app/assets/glyphs",
        "numerals": {str(value): f"numerals/{value}.png" for value in range(20)},
        "tzolkin_signs": {
            name: f"tzolkin/{index + 1:02d}_{_asset_slug(name)}.png"
            for index, name in enumerate(TZOLKIN_NAMES)
        },
        "haab_months": {
            name: f"haab/{index:02d}_{_asset_slug(name)}.png"
            for index, name in enumerate(HAAB_MONTHS)
        },
        "fallbacks": DEFAULT_GLYPH_FALLBACKS,
    }


def _asset_slug(value: str) -> str:
    """Normaliza nombres mayas para sugerir nombres de archivo estables."""

    replacements = {
        "'": "",
        "’": "",
        " ": "_",
    }
    slug = value.lower()
    for source, target in replacements.items():
        slug = slug.replace(source, target)
    return slug


def _resolve_existing_image(base_path: Path, raw_path: str) -> str:
    """Devuelve una ruta absoluta solo si la imagen existe en disco."""

    if not raw_path:
        return ""

    path = Path(raw_path)
    # Las rutas del manifest suelen ser relativas a base_path, pero también se
    # aceptan rutas absolutas o relativas al proyecto para facilitar curaduría.
    candidates = [path] if path.is_absolute() else [base_path / path, PROJECT_ROOT / path]
    for candidate in candidates:
        if candidate.exists() and candidate.is_file():
            return str(candidate.resolve())
    return ""


def _looks_like_image_path(value: str) -> bool:
    return Path(value).suffix.lower() in IMAGE_SUFFIXES


def _text_glyph(value: Any, fallback: str) -> dict[str, str]:
    text = str(value) if value not in (None, "") else fallback
    return {"kind": "text", "value": text}


def _image_or_text_glyph(base_path: Path, value: Any, fallback: dict[str, str]) -> dict[str, str]:
    """Resuelve una entrada del manifest a imagen existente o texto fallback."""

    if isinstance(value, dict):
        image = str(value.get("image") or value.get("path") or "")
        text = str(value.get("text") or value.get("symbol") or fallback.get("value", ""))
    else:
        text_value = str(value) if value not in (None, "") else ""
        image = text_value if _looks_like_image_path(text_value) else ""
        text = "" if image else text_value

    image_path = _resolve_existing_image(base_path, image)
    if image_path:
        return {"kind": "image", "value": image_path}
    # Si la imagen indicada falta, se conserva el texto configurado o el
    # fallback para que la UI nunca dependa de assets completos.
    if text:
        return {"kind": "text", "value": text}
    return fallback


def _fallback_glyph(base_path: Path, value: Any, text_fallback: str) -> dict[str, str]:
    """Permite que los fallbacks también sean imágenes opcionales."""

    fallback = _text_glyph(text_fallback, text_fallback)
    return _image_or_text_glyph(base_path, value, fallback)


def _resolve_mapping(
    base_path: Path,
    mapping: Any,
    fallback: dict[str, str],
    force_fallback: bool = False,
) -> dict[str, dict[str, str]]:
    """Resuelve un grupo completo de glifos del manifest."""

    if not isinstance(mapping, dict):
        return {}
    if force_fallback:
        return {str(key): fallback for key in mapping}
    return {
        str(key): _image_or_text_glyph(base_path, value, fallback)
        for key, value in mapping.items()
    }


def _resolve_glyph_manifest(manifest: dict[str, Any]) -> dict[str, Any]:
    """Normaliza el manifest editable al contrato que consume la UI."""

    mode = str(manifest.get("mode") or "assets")
    base_path = PROJECT_ROOT / str(manifest.get("base_path") or "app/assets/glyphs")
    fallbacks = DEFAULT_GLYPH_FALLBACKS.copy()
    fallbacks.update(manifest.get("fallbacks", {}))
    placeholder_mode = mode == "placeholder"

    numeral_fallbacks = fallbacks.get("numerals", {})
    if not isinstance(numeral_fallbacks, dict):
        numeral_fallbacks = DEFAULT_GLYPH_FALLBACKS["numerals"]
    numeral_symbols = {
        "dot": str(numeral_fallbacks.get("dot") or "•"),
        "bar": str(numeral_fallbacks.get("bar") or "━━━━"),
        "shell": str(numeral_fallbacks.get("shell") or "◎"),
    }

    numeral_mapping = manifest.get("numerals")
    if not isinstance(numeral_mapping, dict):
        # Compatibilidad con manifests anteriores que separaban placeholder y
        # real_glyphs en lugar de usar mapeos directos.
        legacy = manifest.get(mode) or manifest.get("real_glyphs", {})
        numeral_mapping = legacy.get("numerals", {}) if isinstance(legacy, dict) else {}

    resolved_numerals: dict[str, dict[str, str]] = {}
    for value in range(20):
        # El valor 0-19 coincide con el rango usado por Long Count, Tzolk'in y
        # Haab para pintar numerales en el strip visual.
        key = str(value)
        fallback = _text_glyph(_maya_numeral_text(value, numeral_symbols), numeral_symbols["shell"])
        raw_value = "" if placeholder_mode else numeral_mapping.get(key, "")
        resolved_numerals[key] = _image_or_text_glyph(base_path, raw_value, fallback)

    tzolkin_fallbacks = fallbacks.get("tzolkin_signs", {})
    if not isinstance(tzolkin_fallbacks, dict):
        tzolkin_fallbacks = DEFAULT_GLYPH_FALLBACKS["tzolkin_signs"]
    haab_fallbacks = fallbacks.get("haab_months", {})
    if not isinstance(haab_fallbacks, dict):
        haab_fallbacks = DEFAULT_GLYPH_FALLBACKS["haab_months"]

    tzolkin_default = _fallback_glyph(base_path, tzolkin_fallbacks.get("default"), "✦")
    haab_default = _fallback_glyph(base_path, haab_fallbacks.get("default"), "▣")
    pending = _fallback_glyph(base_path, fallbacks.get("pending"), "◌")

    tzolkin_mapping = manifest.get("tzolkin_signs")
    haab_mapping = manifest.get("haab_months")
    if not isinstance(tzolkin_mapping, dict) or not isinstance(haab_mapping, dict):
        # Mantiene operativos manifests antiguos aunque el nuevo formato sea el
        # recomendado para usuarios finales.
        legacy = manifest.get(mode) or manifest.get("real_glyphs", {})
        if isinstance(legacy, dict):
            tzolkin_mapping = tzolkin_mapping if isinstance(tzolkin_mapping, dict) else legacy.get("tzolkin_signs", {})
            haab_mapping = haab_mapping if isinstance(haab_mapping, dict) else legacy.get("haab_months", {})

    resolved_tzolkin = _resolve_mapping(base_path, tzolkin_mapping, tzolkin_default, placeholder_mode)
    resolved_haab = _resolve_mapping(base_path, haab_mapping, haab_default, placeholder_mode)
    resolved_tzolkin["default"] = tzolkin_default
    resolved_haab["default"] = haab_default

    return {
        "mode": mode,
        "base_path": str(base_path.resolve()),
        "pending": pending,
        "numerals": resolved_numerals,
        "tzolkin_signs": resolved_tzolkin,
        "haab_months": resolved_haab,
        "fallbacks": fallbacks,
    }


def load_glyph_manifest(config: dict[str, Any] | None = None) -> dict[str, Any]:
    """Carga y resuelve el manifest de glifos declarado en config.json."""

    config = config or load_config()
    manifest_path = config.get("glyphs", {}).get("manifest", "content/glyph_manifest.json")
    path = PROJECT_ROOT / manifest_path
    manifest = _read_json(path)
    if not manifest:
        manifest = _default_manifest()
    return _resolve_glyph_manifest(manifest)
