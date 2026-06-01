import json
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONTENT_DIR = PROJECT_ROOT / "content"
DEFAULT_LANGUAGE = "es"


def _read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)
    return data if isinstance(data, dict) else {}


def load_config() -> dict[str, Any]:
    return _read_json(CONTENT_DIR / "config.json")


def available_languages() -> dict[str, str]:
    return {"es": "Español", "en": "English"}


def normalize_language(language: str | None) -> str:
    languages = available_languages()
    if language in languages:
        return language
    return DEFAULT_LANGUAGE


def get_default_language(config: dict[str, Any] | None = None) -> str:
    config = config or load_config()
    language = config.get("app", {}).get("default_language", DEFAULT_LANGUAGE)
    return normalize_language(language)


def load_labels(language: str | None = None) -> dict[str, str]:
    resolved_language = normalize_language(language)
    labels = _read_json(CONTENT_DIR / f"labels_{resolved_language}.json")
    if resolved_language != DEFAULT_LANGUAGE:
        fallback = _read_json(CONTENT_DIR / f"labels_{DEFAULT_LANGUAGE}.json")
        fallback.update(labels)
        labels = fallback
    return {str(key): str(value) for key, value in labels.items()}


def get_asset_path(config: dict[str, Any], key: str) -> Path:
    relative_path = config.get("assets", {}).get(key, "")
    return PROJECT_ROOT / relative_path


def load_glyph_manifest(config: dict[str, Any] | None = None) -> dict[str, Any]:
    config = config or load_config()
    manifest_path = config.get("glyphs", {}).get("manifest", "content/glyph_manifest.json")
    path = PROJECT_ROOT / manifest_path
    manifest = _read_json(path)
    if not manifest:
        return {
            "mode": "placeholder",
            "placeholder": {
                "pending": "◌",
                "numerals": {"dot": "•", "bar": "━━━━", "shell": "◎"},
                "tzolkin_signs": {"default": "✦"},
                "haab_months": {"default": "▣"},
            },
            "real_glyphs": {
                "numerals": {"dot": "", "bar": "", "shell": ""},
                "tzolkin_signs": {"default": ""},
                "haab_months": {"default": ""},
            },
        }
    return manifest
