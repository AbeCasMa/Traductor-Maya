from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget, QLabel, QGridLayout, QFrame, QVBoxLayout

from app.core.interaction_state import InteractionState


class StageCard(QFrame):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(10, 10, 10, 10)
        self.layout.setSpacing(6)

        self.symbol = QLabel("◌")
        self.symbol.setAlignment(Qt.AlignCenter)
        self.symbol.setMinimumHeight(76)
        self.symbol.setStyleSheet("font-size: 42px; font-weight: 700; color: #8C5A32;")
        self.label = QLabel()
        self.label.setAlignment(Qt.AlignCenter)
        self.label.setStyleSheet("font-size: 12px; color: #2E1530; font-weight: 800;")

        self.layout.addWidget(self.symbol, 1)
        self.layout.addWidget(self.label)
        self.set_inactive()

    def set_inactive(self, symbol: str = "◌") -> None:
        self.setStyleSheet("background: #E2C0A4; border: 0; border-radius: 8px;")
        self.symbol.setText(symbol)
        self.symbol.setStyleSheet("font-size: 42px; font-weight: 700; color: #9A6848;")

    def set_active(self, symbol: str) -> None:
        self.setStyleSheet("background: #E8CBAF; border: 2px solid #D6A436; border-radius: 8px;")
        self.symbol.setText(symbol)
        self.symbol.setStyleSheet("font-size: 42px; font-weight: 700; color: #6A2F76;")

    def set_done(self, symbol: str) -> None:
        self.setStyleSheet("background: #F0D4B4; border: 2px solid #F0C86A; border-radius: 8px;")
        self.symbol.setText(symbol)
        self.symbol.setStyleSheet("font-size: 42px; font-weight: 700; color: #2D0035;")


class SymbolStageWidget(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.glyphs: dict[str, str] = {
            "year": "◉",
            "month": "▣",
            "day": "✦",
            "pending": "◌",
            "active": "◔",
        }

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 0, 14, 14)
        layout.setSpacing(8)

        self.title = QLabel()
        self.title.setAlignment(Qt.AlignCenter)
        self.title.setStyleSheet("font-size: 18px; font-weight: 800; color: #E0AA2F;")

        grid = QGridLayout()
        grid.setSpacing(10)

        self.year_card = StageCard()
        self.month_card = StageCard()
        self.day_card = StageCard()

        grid.addWidget(self.year_card, 0, 0)
        grid.addWidget(self.month_card, 0, 1)
        grid.addWidget(self.day_card, 0, 2)

        layout.addWidget(self.title)
        layout.addLayout(grid, 1)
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
        self.title.setText(labels.get("symbols_title", ""))
        self.year_card.label.setText(labels.get("year_label", "Year"))
        self.month_card.label.setText(labels.get("month_label", "Month"))
        self.day_card.label.setText(labels.get("day_label", "Day"))

    def update_glyphs(self, glyph_manifest: dict) -> None:
        mode = glyph_manifest.get("mode", "placeholder")
        source = glyph_manifest.get(mode) or glyph_manifest.get("placeholder", {})
        self.glyphs.update({key: str(value) for key, value in source.items() if value})
        self.reset()

    def update_state(self, state: InteractionState) -> None:
        pending = self.glyphs.get("pending", "◌")
        active = self.glyphs.get("active", "◔")
        self.year_card.set_done(self.glyphs.get("year", "◉")) if state.year_complete else self.year_card.set_inactive(pending)
        self.month_card.set_done(self.glyphs.get("month", "▣")) if state.month_complete else (
            self.month_card.set_active(active) if state.year_complete else self.month_card.set_inactive(pending)
        )
        self.day_card.set_done(self.glyphs.get("day", "✦")) if state.day_complete else (
            self.day_card.set_active(active) if state.month_complete else self.day_card.set_inactive(pending)
        )

    def reset(self) -> None:
        pending = self.glyphs.get("pending", "◌")
        self.year_card.set_inactive(pending)
        self.month_card.set_inactive(pending)
        self.day_card.set_inactive(pending)
