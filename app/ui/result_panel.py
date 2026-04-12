from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout, QGridLayout, QFrame

from app.config import CARD_COLOR, ERROR_COLOR, MUTED_TEXT_COLOR, PRIMARY_COLOR, SUCCESS_COLOR, TEXT_COLOR
from app.core.content_loader import get_text
from app.core.maya_converter import MayaDate


class ResultPanel(QWidget):
    def __init__(self, labels: dict | None = None, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.labels = labels or {}
        layout = QVBoxLayout(self)
        layout.setSpacing(14)

        self.title = QLabel(get_text(self.labels, "result", "title"))
        self.title.setStyleSheet(f"font-size: 24px; font-weight: 700; color: {TEXT_COLOR};")

        self.status = QLabel(get_text(self.labels, "result", "empty"))
        self.status.setStyleSheet(f"font-size: 14px; color: {MUTED_TEXT_COLOR};")

        self.long_count = self._make_card(get_text(self.labels, "result", "long_count_label"), "—")
        self.tzolkin = self._make_card(get_text(self.labels, "result", "tzolkin_label"), "—")
        self.haab = self._make_card(get_text(self.labels, "result", "haab_label"), "—")

        grid = QGridLayout()
        grid.setSpacing(14)
        grid.addWidget(self.long_count, 0, 0, 1, 2)
        grid.addWidget(self.tzolkin, 1, 0)
        grid.addWidget(self.haab, 1, 1)

        layout.addWidget(self.title)
        layout.addWidget(self.status)
        layout.addLayout(grid)
        self.setStyleSheet(f"background: {CARD_COLOR}; border-radius: 22px; padding: 12px;")

    def _make_card(self, label_text: str, value_text: str) -> QFrame:
        card = QFrame()
        card.setStyleSheet("background: white; border: 2px solid #E7DDF2; border-radius: 20px;")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 18, 18, 18)
        label = QLabel(label_text)
        label.setStyleSheet(f"font-size: 13px; color: {MUTED_TEXT_COLOR}; font-weight: 600;")
        value = QLabel(value_text)
        value.setProperty("value_label", True)
        value.setStyleSheet(f"font-size: 24px; color: {TEXT_COLOR}; font-weight: 700;")
        layout.addWidget(label)
        layout.addWidget(value)
        card.value_label = value
        return card

    def show_preview(self, steps_completed: int) -> None:
        messages = {
            0: get_text(self.labels, "result", "empty"),
            1: get_text(self.labels, "result", "year_captured"),
            2: get_text(self.labels, "result", "month_captured"),
            3: get_text(self.labels, "result", "date_complete"),
        }
        self.status.setText(messages.get(steps_completed, messages[0]))
        self.status.setStyleSheet(f"font-size: 14px; color: {MUTED_TEXT_COLOR};")

    def show_result(self, result: MayaDate) -> None:
        self.status.setText(get_text(self.labels, "result", "success"))
        self.status.setStyleSheet(f"font-size: 14px; color: {SUCCESS_COLOR};")
        self.long_count.value_label.setText(result.long_count)
        self.tzolkin.value_label.setText(result.tzolkin)
        self.haab.value_label.setText(result.haab)

    def show_error(self, message: str) -> None:
        self.status.setText(message)
        self.status.setStyleSheet(f"font-size: 14px; color: {ERROR_COLOR};")
        self.long_count.value_label.setText("—")
        self.tzolkin.value_label.setText("—")
        self.haab.value_label.setText("—")

    def reset(self) -> None:
        self.status.setText(get_text(self.labels, "result", "empty"))
        self.status.setStyleSheet(f"font-size: 14px; color: {MUTED_TEXT_COLOR};")
        self.long_count.value_label.setText("—")
        self.tzolkin.value_label.setText("—")
        self.haab.value_label.setText("—")
