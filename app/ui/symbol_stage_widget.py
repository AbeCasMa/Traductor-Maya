from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QWidget, QLabel, QFrame, QHBoxLayout, QVBoxLayout

from app.core.interaction_state import InteractionState
from app.core.maya_converter import MayaDate


DEFAULT_NUMERAL_SYMBOLS = {
    "dot": "•",
    "bar": "━━━━",
    "shell": "◎",
    "pending": "◌",
}


GlyphAsset = str | dict[str, str]


def asset_text(asset: GlyphAsset, fallback: str) -> str:
    """Extrae texto de un asset resuelto o usa fallback."""

    if isinstance(asset, dict):
        return str(asset.get("value") or fallback) if asset.get("kind") == "text" else fallback
    return str(asset or fallback)


def asset_image_path(asset: GlyphAsset) -> str:
    """Devuelve ruta de imagen solo para assets resueltos como imagen."""

    if isinstance(asset, dict) and asset.get("kind") == "image":
        return str(asset.get("value") or "")
    return ""


def maya_numeral_text(value: int, symbols: dict[str, str]) -> str:
    """Representa un número maya con puntos, barras y concha en texto."""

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


class MayaNumeralMark(QFrame):
    """Celda visual para un numeral maya: imagen si existe, texto si falta."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.current_image_path = ""

        layout = QVBoxLayout(self)
        layout.setContentsMargins(2, 4, 2, 4)
        layout.setSpacing(0)

        self.symbol = QLabel(DEFAULT_NUMERAL_SYMBOLS["pending"])
        self.symbol.setAlignment(Qt.AlignCenter)
        self.symbol.setMinimumSize(42, 82)
        self.symbol.setStyleSheet("font-size: 18px; color: #9A6848; font-weight: 900;")

        layout.addWidget(self.symbol, 1)
        self.set_pending(DEFAULT_NUMERAL_SYMBOLS["pending"])

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if self.current_image_path:
            # Al cambiar tamaño se reescala el pixmap desde el archivo original.
            self._set_image(self.current_image_path)

    def set_pending(self, asset: GlyphAsset) -> None:
        if self._set_asset_image(asset):
            return
        self.current_image_path = ""
        self.symbol.setPixmap(QPixmap())
        self.symbol.setText(asset_text(asset, DEFAULT_NUMERAL_SYMBOLS["pending"]))
        self.setStyleSheet("background: transparent; border: 0;")
        self.symbol.setStyleSheet("font-size: 24px; color: #9A6848; font-weight: 900;")

    def set_numeral(self, asset: GlyphAsset) -> None:
        if self._set_asset_image(asset):
            return
        self.current_image_path = ""
        self.symbol.setPixmap(QPixmap())
        self.symbol.setText(asset_text(asset, DEFAULT_NUMERAL_SYMBOLS["shell"]))
        self.setStyleSheet("background: transparent; border: 0;")
        self.symbol.setStyleSheet("font-size: 17px; color: #2D0035; font-weight: 900;")

    def _set_asset_image(self, asset: GlyphAsset) -> bool:
        """Intenta pintar imagen y avisa si debe usarse texto fallback."""

        image_path = asset_image_path(asset)
        if not image_path:
            return False
        self.current_image_path = image_path
        self.setStyleSheet("background: transparent; border: 0;")
        self.symbol.setStyleSheet("background: transparent;")
        return self._set_image(image_path)

    def _set_image(self, image_path: str) -> bool:
        pixmap = QPixmap(image_path)
        if pixmap.isNull():
            return False
        target_size = self.symbol.size()
        if target_size.width() <= 0 or target_size.height() <= 0:
            target_size = self.symbol.minimumSize()
        self.symbol.setText("")
        self.symbol.setPixmap(pixmap.scaled(target_size, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        return True


class MayaGlyphMark(QFrame):
    """Celda visual para glifos de calendario Tzolk'in o Haab."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.current_image_path = ""

        layout = QVBoxLayout(self)
        layout.setContentsMargins(2, 4, 2, 4)
        layout.setSpacing(0)

        self.symbol = QLabel("◌")
        self.symbol.setAlignment(Qt.AlignCenter)
        self.symbol.setMinimumSize(58, 82)
        self.symbol.setStyleSheet("font-size: 42px; color: #9A6848; font-weight: 800;")

        layout.addWidget(self.symbol, 1)
        self.set_pending("◌")

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if self.current_image_path:
            # Mantiene la imagen nítida y centrada cuando cambia el layout.
            self._set_image(self.current_image_path)

    def set_pending(self, asset: GlyphAsset) -> None:
        if self._set_asset_image(asset):
            return
        self.current_image_path = ""
        self.symbol.setPixmap(QPixmap())
        self.symbol.setText(asset_text(asset, "◌"))
        self.setStyleSheet("background: transparent; border: 0;")
        self.symbol.setStyleSheet("font-size: 44px; color: #9A6848; font-weight: 800;")

    def set_glyph(self, asset: GlyphAsset) -> None:
        if self._set_asset_image(asset):
            return
        self.current_image_path = ""
        self.symbol.setPixmap(QPixmap())
        self.symbol.setText(asset_text(asset, "✦"))
        self.setStyleSheet("background: transparent; border: 0;")
        self.symbol.setStyleSheet("font-size: 46px; color: #2D0035; font-weight: 800;")

    def _set_asset_image(self, asset: GlyphAsset) -> bool:
        """Intenta pintar imagen y deja caer a texto si no hay pixmap válido."""

        image_path = asset_image_path(asset)
        if not image_path:
            return False
        self.current_image_path = image_path
        self.setStyleSheet("background: transparent; border: 0;")
        self.symbol.setStyleSheet("background: transparent;")
        return self._set_image(image_path)

    def _set_image(self, image_path: str) -> bool:
        pixmap = QPixmap(image_path)
        if pixmap.isNull():
            return False
        target_size = self.symbol.size()
        if target_size.width() <= 0 or target_size.height() <= 0:
            target_size = self.symbol.minimumSize()
        self.symbol.setText("")
        self.symbol.setPixmap(pixmap.scaled(target_size, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        return True


class GlyphSection(QWidget):
    """Grupo de marcas usado por los cinco componentes de Cuenta Larga."""

    def __init__(self, marker_count: int, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        self.label = QLabel()
        self.label.setAlignment(Qt.AlignCenter)
        self.label.setStyleSheet("font-size: 11px; color: #6A2F76; font-weight: 900;")

        self.mark_row = QHBoxLayout()
        self.mark_row.setSpacing(2)
        self.marks = [MayaNumeralMark() for _ in range(marker_count)]
        for mark in self.marks:
            self.mark_row.addWidget(mark, 1)

        layout.addWidget(self.label)
        layout.addLayout(self.mark_row, 1)

    def set_pending(self, symbol: GlyphAsset) -> None:
        for mark in self.marks:
            mark.set_pending(symbol)


class CalendarPairSection(QWidget):
    """Par visual numeral + glifo para Tzolk'in y Haab."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        self.label = QLabel()
        self.label.setAlignment(Qt.AlignCenter)
        self.label.setStyleSheet("font-size: 11px; color: #6A2F76; font-weight: 900;")

        self.mark_row = QHBoxLayout()
        self.mark_row.setSpacing(2)
        self.numeral = MayaNumeralMark()
        self.glyph = MayaGlyphMark()
        self.mark_row.addWidget(self.numeral, 1)
        self.mark_row.addWidget(self.glyph, 1)

        layout.addWidget(self.label)
        layout.addLayout(self.mark_row, 1)

    def set_pending(self, symbol: GlyphAsset) -> None:
        self.numeral.set_pending(symbol)
        self.glyph.set_pending(symbol)

    def set_done(self, numeral: GlyphAsset, glyph: GlyphAsset) -> None:
        self.numeral.set_numeral(numeral)
        self.glyph.set_glyph(glyph)


class StripDivider(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 24, 0, 6)
        self.symbol = QLabel("◆")
        self.symbol.setAlignment(Qt.AlignCenter)
        self.symbol.setStyleSheet("font-size: 13px; color: rgba(106, 47, 118, 145); font-weight: 900;")
        layout.addWidget(self.symbol, 1)


class MayaGlyphStrip(QFrame):
    """Composición visual completa de Cuenta Larga, Tzolk'in y Haab."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(18, 14, 18, 14)
        layout.setSpacing(8)

        self.long_count = GlyphSection(5)
        self.tzolkin = CalendarPairSection()
        self.haab = CalendarPairSection()

        layout.addWidget(self.long_count, 5)
        layout.addWidget(StripDivider())
        layout.addWidget(self.tzolkin, 2)
        layout.addWidget(StripDivider())
        layout.addWidget(self.haab, 2)

        self.setStyleSheet(
            """
            MayaGlyphStrip {
                background: #E7C7A8;
                border: 2px solid #D6A436;
                border-radius: 8px;
            }
            """
        )

    def update_labels(self, labels: dict[str, str]) -> None:
        self.long_count.label.setText(labels.get("long_count_label", "Long Count"))
        self.tzolkin.label.setText(labels.get("tzolkin_label", "Tzolk'in"))
        self.haab.label.setText(labels.get("haab_label", "Haab"))

    def set_pending(self, symbol: GlyphAsset) -> None:
        self.long_count.set_pending(symbol)
        self.tzolkin.set_pending(symbol)
        self.haab.set_pending(symbol)

    def set_done(
        self,
        long_count_assets: list[GlyphAsset],
        tzolkin_numeral: GlyphAsset,
        tzolkin_glyph: GlyphAsset,
        haab_numeral: GlyphAsset,
        haab_glyph: GlyphAsset,
    ) -> None:
        """Distribuye assets ya resueltos en las secciones del strip."""

        for index, mark in enumerate(self.long_count.marks):
            mark.set_numeral(
                long_count_assets[index] if index < len(long_count_assets) else DEFAULT_NUMERAL_SYMBOLS["shell"]
            )
        self.tzolkin.set_done(tzolkin_numeral, tzolkin_glyph)
        self.haab.set_done(haab_numeral, haab_glyph)


class SymbolStageWidget(QWidget):
    """Adaptador entre MayaDate del core y la representación visual de glifos."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.glyphs: dict[str, object] = {
            "pending": {"kind": "text", "value": "◌"},
            "numerals": {},
            "tzolkin_signs": {"default": {"kind": "text", "value": "✦"}},
            "haab_months": {"default": {"kind": "text", "value": "▣"}},
        }

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 0, 14, 14)
        layout.setSpacing(8)

        self.title = QLabel()
        self.title.setAlignment(Qt.AlignCenter)
        self.title.setStyleSheet("font-size: 18px; font-weight: 800; color: #E0AA2F;")

        self.glyph_strip = MayaGlyphStrip()

        layout.addWidget(self.title)
        layout.addWidget(self.glyph_strip, 1)
        self.setStyleSheet(
            """
            SymbolStageWidget {
                background: rgba(42, 0, 46, 210);
                border: 1px solid #C9872C;
                border-radius: 10px;
            }
            """
        )

    def update_labels(self, labels: dict[str, str]) -> None:
        self.title.setText(labels.get("visual_date_title", labels.get("symbols_title", "")))
        self.glyph_strip.update_labels(labels)

    def update_glyphs(self, glyph_manifest: dict) -> None:
        """Recibe el manifest resuelto por el core sin resolver rutas en la UI."""

        self.glyphs.update(
            {
                key: value
                for key, value in glyph_manifest.items()
                if key in {"pending", "numerals", "tzolkin_signs", "haab_months"} and value
            }
        )
        self.reset()

    def update_state(self, state: InteractionState) -> None:
        self.reset()

    def show_result(self, result: MayaDate) -> None:
        """Convierte los textos de MayaDate en assets visuales del manifest."""

        self.glyph_strip.set_done(
            self._long_count_numerals(result.long_count),
            self._numeral_asset(self._leading_number(result.tzolkin)),
            self._calendar_glyph(result.tzolkin, "tzolkin_signs", "✦"),
            self._numeral_asset(self._leading_number(result.haab)),
            self._calendar_glyph(result.haab, "haab_months", "▣"),
        )

    def reset(self) -> None:
        pending = self.glyphs.get("pending", {"kind": "text", "value": "◌"})
        self.glyph_strip.set_pending(pending if isinstance(pending, (dict, str)) else "◌")

    def _long_count_numerals(self, long_count: str) -> list[GlyphAsset]:
        values = [int(part) for part in long_count.split(".") if part.isdigit()]
        return [self._numeral_asset(value) for value in values]

    def _leading_number(self, calendar_value: str) -> int:
        first_part = calendar_value.split(" ", 1)[0]
        return int(first_part) if first_part.isdigit() else 0

    def _calendar_glyph(self, calendar_value: str, manifest_key: str, fallback: str) -> GlyphAsset:
        """Busca el glifo nominal de Tzolk'in/Haab y aplica fallback."""

        glyphs = self.glyphs.get(manifest_key, {})
        if not isinstance(glyphs, dict):
            return fallback

        name = calendar_value.split(" ", 1)[1] if " " in calendar_value else ""
        value = glyphs.get(name) or glyphs.get("default") or fallback
        return value if isinstance(value, (dict, str)) else fallback

    def _numeral_asset(self, value: int) -> GlyphAsset:
        """Usa imagen de numeral 0-19 o genera texto con puntos/barras."""

        numerals = self.glyphs.get("numerals", {})
        if isinstance(numerals, dict):
            glyph = numerals.get(str(value))
            if isinstance(glyph, (dict, str)):
                return glyph
        return maya_numeral_text(value, self._numeral_symbols())

    def _numeral_symbols(self) -> dict[str, str]:
        symbols = self.glyphs.get("numerals", {})
        if not isinstance(symbols, dict):
            return DEFAULT_NUMERAL_SYMBOLS

        merged = DEFAULT_NUMERAL_SYMBOLS.copy()
        text_symbols = {
            str(key): str(value)
            for key, value in symbols.items()
            if key in DEFAULT_NUMERAL_SYMBOLS and isinstance(value, str) and value
        }
        merged.update(text_symbols)
        return merged
