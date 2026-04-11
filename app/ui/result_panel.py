from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout, QGridLayout, QFrame

from app.config import CARD_COLOR, ERROR_COLOR, MUTED_TEXT_COLOR, PRIMARY_COLOR, SUCCESS_COLOR, TEXT_COLOR
from app.core.maya_converter import MayaDate


class ResultPanel(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setSpacing(14)

        self.title = QLabel("Resultado")
        self.title.setStyleSheet(f"font-size: 24px; font-weight: 700; color: {TEXT_COLOR};")

        self.status = QLabel("Completa la fecha para ver el resultado.")
        self.status.setStyleSheet(f"font-size: 14px; color: {MUTED_TEXT_COLOR};")

        self.long_count = self._make_card("Cuenta Larga", "—")
        self.tzolkin = self._make_card("Tzolk'in", "—")
        self.haab = self._make_card("Haab", "—")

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
            0: "Completa la fecha para ver el resultado.",
            1: "Año capturado. La interfaz ya está construyendo la representación.",
            2: "Mes capturado. Falta el día para revelar el resultado final.",
            3: "Fecha completa. Procesando equivalencia maya...",
        }
        self.status.setText(messages.get(steps_completed, messages[0]))

    def show_result(self, result: MayaDate) -> None:
        self.status.setText("Equivalencia maya calculada correctamente.")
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
        self.status.setText("Completa la fecha para ver el resultado.")
        self.status.setStyleSheet(f"font-size: 14px; color: {MUTED_TEXT_COLOR};")
        self.long_count.value_label.setText("—")
        self.tzolkin.value_label.setText("—")
        self.haab.value_label.setText("—")
