from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget, QLabel, QGridLayout, QFrame, QVBoxLayout

from app.config import ACCENT_COLOR, CARD_COLOR, MUTED_TEXT_COLOR, PRIMARY_COLOR, PRIMARY_DARK, SUCCESS_COLOR, TEXT_COLOR
from app.core.interaction_state import InteractionState


class StageCard(QFrame):
    def __init__(self, title: str, helper: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setFrameShape(QFrame.NoFrame)
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(18, 18, 18, 18)
        self.layout.setSpacing(10)

        self.title = QLabel(title)
        self.title.setStyleSheet(f"font-size: 18px; font-weight: 700; color: {TEXT_COLOR};")
        self.helper = QLabel(helper)
        self.helper.setWordWrap(True)
        self.helper.setStyleSheet(f"font-size: 13px; color: {MUTED_TEXT_COLOR};")
        self.symbol = QLabel("◌")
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
        self.symbol.setText("◌")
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
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        layout = QGridLayout(self)
        layout.setSpacing(16)

        self.year_card = StageCard("Año", "El primer bloque se activa al completar el año")
        self.month_card = StageCard("Mes", "El segundo bloque se activa al capturar el mes")
        self.day_card = StageCard("Día", "El tercer bloque se activa al capturar el día")

        layout.addWidget(self.year_card, 0, 0)
        layout.addWidget(self.month_card, 0, 1)
        layout.addWidget(self.day_card, 0, 2)

    def update_state(self, state: InteractionState) -> None:
        self.year_card.set_done("◉") if state.year_complete else self.year_card.set_inactive()
        self.month_card.set_done("▣") if state.month_complete else (
            self.month_card.set_active("◔") if state.year_complete else self.month_card.set_inactive()
        )
        self.day_card.set_done("✦") if state.day_complete else (
            self.day_card.set_active("◔") if state.month_complete else self.day_card.set_inactive()
        )

    def reset(self) -> None:
        self.year_card.set_inactive()
        self.month_card.set_inactive()
        self.day_card.set_inactive()
