from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QIntValidator
from PySide6.QtWidgets import QWidget, QHBoxLayout, QLineEdit, QLabel, QVBoxLayout

from app.config import CARD_COLOR, MUTED_TEXT_COLOR, PRIMARY_COLOR, TEXT_COLOR
from app.core.content_loader import get_text


class DateInputWidget(QWidget):
    changed = Signal(str, str, str)
    completed = Signal(str, str, str)

    def __init__(self, labels: dict | None = None, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.labels = labels or {}

        root = QVBoxLayout(self)
        root.setSpacing(10)

        title = QLabel(get_text(self.labels, "date_input", "title"))
        title.setStyleSheet(f"font-size: 24px; font-weight: 700; color: {TEXT_COLOR};")
        subtitle = QLabel(get_text(self.labels, "date_input", "intro_text"))
        subtitle.setStyleSheet(f"font-size: 14px; color: {MUTED_TEXT_COLOR};")

        fields = QHBoxLayout()
        fields.setSpacing(16)

        self.year_input = self._build_input(
            get_text(self.labels, "date_input", "year_label"),
            get_text(self.labels, "date_input", "year_placeholder"),
            4,
        )
        self.month_input = self._build_input(
            get_text(self.labels, "date_input", "month_label"),
            get_text(self.labels, "date_input", "month_placeholder"),
            2,
        )
        self.day_input = self._build_input(
            get_text(self.labels, "date_input", "day_label"),
            get_text(self.labels, "date_input", "day_placeholder"),
            2,
        )

        fields.addWidget(self.year_input.parent())
        fields.addWidget(self.month_input.parent())
        fields.addWidget(self.day_input.parent())

        root.addWidget(title)
        root.addWidget(subtitle)
        root.addLayout(fields)

        for field in (self.year_input, self.month_input, self.day_input):
            field.textChanged.connect(self._emit_changed)
            field.textChanged.connect(self._advance_focus)

        self.setStyleSheet(f"background: {CARD_COLOR}; border-radius: 22px; padding: 10px;")

    def _build_input(self, label_text: str, placeholder: str, max_length: int) -> QLineEdit:
        container = QWidget(self)
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        label = QLabel(label_text)
        label.setStyleSheet(f"font-size: 14px; color: {MUTED_TEXT_COLOR}; font-weight: 600;")

        input_field = QLineEdit()
        input_field.setAlignment(Qt.AlignCenter)
        input_field.setPlaceholderText(placeholder)
        input_field.setMaxLength(max_length)
        input_field.setValidator(QIntValidator())
        input_field.setFixedHeight(64)
        input_field.setStyleSheet(
            f"""
            QLineEdit {{
                background: white;
                border: 2px solid #D9C9EA;
                border-radius: 18px;
                color: {TEXT_COLOR};
                font-size: 24px;
                font-weight: 700;
                padding: 8px 12px;
            }}
            QLineEdit:focus {{
                border-color: {PRIMARY_COLOR};
            }}
            """
        )

        layout.addWidget(label)
        layout.addWidget(input_field)
        return input_field

    def _advance_focus(self) -> None:
        if len(self.year_input.text()) == 4 and self.month_input.hasFocus() is False and self.year_input.hasFocus():
            self.month_input.setFocus()
        if len(self.month_input.text()) == 2 and self.day_input.hasFocus() is False and self.month_input.hasFocus():
            self.day_input.setFocus()

    def _emit_changed(self) -> None:
        year, month, day = self.current_values()
        self.changed.emit(year, month, day)
        if len(year) == 4 and len(month) >= 1 and len(day) >= 1:
            self.completed.emit(year, month, day)

    def current_values(self) -> tuple[str, str, str]:
        return (
            self.year_input.text().strip(),
            self.month_input.text().strip(),
            self.day_input.text().strip(),
        )

    def clear_all(self) -> None:
        self.year_input.clear()
        self.month_input.clear()
        self.day_input.clear()
        self.year_input.setFocus()
