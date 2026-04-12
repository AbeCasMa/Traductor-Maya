from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget, QLabel, QGridLayout, QFrame, QVBoxLayout

from app.config import ACCENT_COLOR, CARD_COLOR, MUTED_TEXT_COLOR, PRIMARY_COLOR, PRIMARY_DARK, SUCCESS_COLOR, TEXT_COLOR
from app.core.interaction_state import InteractionState


class StageCard(QFrame):
    def __init__(self, title: str, helper: str, inactive_symbol: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.inactive_symbol = inactive_symbol
        self.setFrameShape(QFrame.NoFrame)
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(18, 18, 18, 18)
        self.layout.setSpacing(10)

        self.title = QLabel(title)
        self.title.setStyleSheet(f"font-size: 18px; font-weight: 700; color: {TEXT_COLOR};")
        self.helper = QLabel(helper)
        self.helper.setWordWrap(True)
        self.helper.setStyleSheet(f"font-size: 13px; color: {MUTED_TEXT_COLOR};")
        self.symbol = QLabel(self.inactive_symbol)
        self.symbol.setAlignment(Qt.AlignCenter)
        self.symbol.setStyleSheet(f"font-size: 44px; font-weight: 700; color: {ACCENT_COLOR};")

        self.layout.addWidget(self.title)
        self.layout.addWidget(self.symbol, 1)
        self.layout.addWidget(self.helper)
        self.set_inactive()

    def set_inactive(self) -> None:
        self.setStyleSheet(
            f"background: {CARD_COLOR}; border: 2px solid #E7DDF2; border-radius: 22px;"
        )
        self.symbol.setText(self.inactive_symbol)
        self.symbol.setStyleSheet(f"font-size: 44px; font-weight: 700; color: {ACCENT_COLOR};")

    def set_active(self, symbol: str) -> None:
        self.setStyleSheet(
            f"background: #F3ECFA; border: 2px solid {PRIMARY_COLOR}; border-radius: 22px;"
        )
        self.symbol.setText(symbol)
        self.symbol.setStyleSheet(f"font-size: 44px; font-weight: 700; color: {PRIMARY_DARK};")

    def set_done(self, symbol: str) -> None:
        self.setStyleSheet(
            f"background: #EEF8F1; border: 2px solid {SUCCESS_COLOR}; border-radius: 22px;"
        )
        self.symbol.setText(symbol)
        self.symbol.setStyleSheet(f"font-size: 44px; font-weight: 700; color: {SUCCESS_COLOR};")


class SymbolStageWidget(QWidget):
    def __init__(
        self,
        glyph_content: dict | None = None,
        mode: str = "placeholder",
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.mode = mode
        self.glyph_content = glyph_content or {}
        self.symbols = self.glyph_content.get("symbols", {})
        self.cards = self.glyph_content.get("cards", {})
        layout = QGridLayout(self)
        layout.setSpacing(16)

        self.year_card = self._build_stage_card("year")
        self.month_card = self._build_stage_card("month")
        self.day_card = self._build_stage_card("day")

        layout.addWidget(self.year_card, 0, 0)
        layout.addWidget(self.month_card, 0, 1)
        layout.addWidget(self.day_card, 0, 2)

    def _build_stage_card(self, key: str) -> StageCard:
        card_content = self.cards.get(key, {})
        return StageCard(
            card_content.get("title", key.title()),
            card_content.get("helper", ""),
            self.symbols.get("inactive", "◌"),
        )

    def update_state(self, state: InteractionState) -> None:
        active = self.symbols.get("active", "◔")
        if state.year_complete:
            self.year_card.set_done(self.symbols.get("year_done", "◉"))
        else:
            self.year_card.set_inactive()

        if state.month_complete:
            self.month_card.set_done(self.symbols.get("month_done", "▣"))
        elif state.year_complete:
            self.month_card.set_active(active)
        else:
            self.month_card.set_inactive()

        if state.day_complete:
            self.day_card.set_done(self.symbols.get("day_done", "✦"))
        elif state.month_complete:
            self.day_card.set_active(active)
        else:
            self.day_card.set_inactive()

    def reset(self) -> None:
        self.year_card.set_inactive()
        self.month_card.set_inactive()
        self.day_card.set_inactive()
