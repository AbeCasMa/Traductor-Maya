from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget, QLabel, QFrame, QHBoxLayout, QVBoxLayout

from app.core.interaction_state import InteractionState
from app.core.maya_converter import MayaDate


DEFAULT_NUMERAL_SYMBOLS = {
    "dot": "•",
    "bar": "━━━━",
    "shell": "◎",
    "pending": "◌",
}


def maya_numeral_text(value: int, symbols: dict[str, str]) -> str:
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
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(2, 4, 2, 4)
        layout.setSpacing(0)

        self.symbol = QLabel(DEFAULT_NUMERAL_SYMBOLS["pending"])
        self.symbol.setAlignment(Qt.AlignCenter)
        self.symbol.setMinimumSize(42, 82)
        self.symbol.setStyleSheet("font-size: 18px; color: #9A6848; font-weight: 900;")

        layout.addWidget(self.symbol, 1)
        self.set_pending(DEFAULT_NUMERAL_SYMBOLS["pending"])

    def set_pending(self, symbol: str) -> None:
        self.symbol.setText(symbol)
        self.setStyleSheet("background: transparent; border: 0;")
        self.symbol.setStyleSheet("font-size: 24px; color: #9A6848; font-weight: 900;")

    def set_numeral(self, text: str) -> None:
        self.symbol.setText(text)
        self.setStyleSheet("background: transparent; border: 0;")
        self.symbol.setStyleSheet("font-size: 17px; color: #2D0035; font-weight: 900;")


class MayaGlyphMark(QFrame):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(2, 4, 2, 4)
        layout.setSpacing(0)

        self.symbol = QLabel("◌")
        self.symbol.setAlignment(Qt.AlignCenter)
        self.symbol.setMinimumSize(58, 82)
        self.symbol.setStyleSheet("font-size: 42px; color: #9A6848; font-weight: 800;")

        layout.addWidget(self.symbol, 1)
        self.set_pending("◌")

    def set_pending(self, symbol: str) -> None:
        self.symbol.setText(symbol)
        self.setStyleSheet("background: transparent; border: 0;")
        self.symbol.setStyleSheet("font-size: 44px; color: #9A6848; font-weight: 800;")

    def set_glyph(self, symbol: str) -> None:
        self.symbol.setText(symbol)
        self.setStyleSheet("background: transparent; border: 0;")
        self.symbol.setStyleSheet("font-size: 46px; color: #2D0035; font-weight: 800;")


class GlyphSection(QWidget):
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

    def set_pending(self, symbol: str) -> None:
        for mark in self.marks:
            mark.set_pending(symbol)


class CalendarPairSection(QWidget):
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

    def set_pending(self, symbol: str) -> None:
        self.numeral.set_pending(symbol)
        self.glyph.set_pending(symbol)

    def set_done(self, numeral_text: str, glyph: str) -> None:
        self.numeral.set_numeral(numeral_text)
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

    def set_pending(self, symbol: str) -> None:
        self.long_count.set_pending(symbol)
        self.tzolkin.set_pending(symbol)
        self.haab.set_pending(symbol)

    def set_done(
        self,
        long_count_texts: list[str],
        tzolkin_text: str,
        tzolkin_glyph: str,
        haab_text: str,
        haab_glyph: str,
    ) -> None:
        for index, mark in enumerate(self.long_count.marks):
            mark.set_numeral(long_count_texts[index] if index < len(long_count_texts) else DEFAULT_NUMERAL_SYMBOLS["shell"])
        self.tzolkin.set_done(tzolkin_text, tzolkin_glyph)
        self.haab.set_done(haab_text, haab_glyph)


class SymbolStageWidget(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.glyphs: dict[str, object] = {
            "pending": "◌",
            "numerals": DEFAULT_NUMERAL_SYMBOLS,
            "tzolkin_signs": {"default": "✦"},
            "haab_months": {"default": "▣"},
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
        mode = glyph_manifest.get("mode", "placeholder")
        source = glyph_manifest.get(mode) or glyph_manifest.get("placeholder", {})
        self.glyphs.update({key: value for key, value in source.items() if value})
        self.reset()

    def update_state(self, state: InteractionState) -> None:
        self.reset()

    def show_result(self, result: MayaDate) -> None:
        self.glyph_strip.set_done(
            self._long_count_numerals(result.long_count),
            maya_numeral_text(self._leading_number(result.tzolkin), self._numeral_symbols()),
            self._calendar_glyph(result.tzolkin, "tzolkin_signs", "✦"),
            maya_numeral_text(self._leading_number(result.haab), self._numeral_symbols()),
            self._calendar_glyph(result.haab, "haab_months", "▣"),
        )

    def reset(self) -> None:
        self.glyph_strip.set_pending(str(self.glyphs.get("pending", "◌")))

    def _long_count_numerals(self, long_count: str) -> list[str]:
        symbols = self._numeral_symbols()
        values = [int(part) for part in long_count.split(".") if part.isdigit()]
        return [maya_numeral_text(value, symbols) for value in values]

    def _leading_number(self, calendar_value: str) -> int:
        first_part = calendar_value.split(" ", 1)[0]
        return int(first_part) if first_part.isdigit() else 0

    def _calendar_glyph(self, calendar_value: str, manifest_key: str, fallback: str) -> str:
        glyphs = self.glyphs.get(manifest_key, {})
        if not isinstance(glyphs, dict):
            return fallback

        name = calendar_value.split(" ", 1)[1] if " " in calendar_value else ""
        return str(glyphs.get(name) or glyphs.get("default") or fallback)

    def _numeral_symbols(self) -> dict[str, str]:
        symbols = self.glyphs.get("numerals", {})
        if not isinstance(symbols, dict):
            return DEFAULT_NUMERAL_SYMBOLS

        merged = DEFAULT_NUMERAL_SYMBOLS.copy()
        merged.update({str(key): str(value) for key, value in symbols.items() if value})
        return merged
