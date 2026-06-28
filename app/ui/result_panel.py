from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout, QGridLayout, QFrame

from app.config import ERROR_COLOR, SUCCESS_COLOR
from app.core.maya_converter import MayaDate


class ResultPanel(QWidget):
    """Panel textual que muestra el estado y los calendarios convertidos."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.labels: dict[str, str] = {}

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 14, 18, 18)
        layout.setSpacing(8)

        self.title = QLabel()
        self.title.setStyleSheet("font-size: 15px; font-weight: 800; color: #E0AA2F;")

        self.status = QLabel()
        self.status.setWordWrap(True)
        self.status.setStyleSheet("font-size: 13px; color: #F4E7C5;")

        self.long_count = self._make_card()
        self.tzolkin = self._make_card()
        self.haab = self._make_card()

        grid = QGridLayout()
        grid.setSpacing(0)
        grid.addWidget(self.long_count, 0, 0, 1, 2)
        grid.addWidget(self.tzolkin, 1, 0)
        grid.addWidget(self.haab, 1, 1)

        layout.addWidget(self.title)
        layout.addWidget(self.status)
        layout.addLayout(grid, 1)
        self.setStyleSheet(
            """
            ResultPanel {
                background: rgba(42, 0, 46, 220);
                border: 1px solid #C9872C;
                border-radius: 10px;
            }
            """
        )

    def _make_card(self) -> QFrame:
        """Crea una tarjeta reutilizable para Long Count, Tzolk'in y Haab."""

        card = QFrame()
        card.setStyleSheet(
            """
            QFrame {
                background: rgba(38, 0, 45, 190);
                border: 1px solid #9B6528;
                border-radius: 0;
            }
            """
        )
        layout = QVBoxLayout(card)
        layout.setContentsMargins(14, 9, 14, 9)
        layout.setSpacing(4)
        label = QLabel()
        label.setStyleSheet("font-size: 12px; color: #E0AA2F; font-weight: 800;")
        value = QLabel("—")
        value.setWordWrap(True)
        value.setStyleSheet("font-size: 21px; color: #FFFFFF; font-weight: 800;")
        layout.addWidget(label)
        layout.addWidget(value)
        # Qt permite adjuntar estos atributos dinámicos; aquí simplifican la
        # actualización de las tres tarjetas sin crear una clase adicional.
        card.label = label
        card.value_label = value
        return card

    def update_labels(self, labels: dict[str, str]) -> None:
        """Actualiza textos localizados sin borrar resultados ya visibles."""

        self.labels = labels
        self.title.setText(labels.get("result_title", ""))
        self.long_count.label.setText(labels.get("long_count_label", "Long Count"))
        self.tzolkin.label.setText(labels.get("tzolkin_label", "Tzolk'in"))
        self.haab.label.setText(labels.get("haab_label", "Haab"))
        if self.long_count.value_label.text() == "—":
            self.reset()

    def show_preview(self, steps_completed: int) -> None:
        """Muestra progreso de captura antes de tener una conversión válida."""

        messages = {
            0: self.labels.get("status_idle", ""),
            1: self.labels.get("status_year", ""),
            2: self.labels.get("status_month", ""),
            3: self.labels.get("status_complete", ""),
        }
        self.status.setText(messages.get(steps_completed, messages[0]))
        self.status.setStyleSheet("font-size: 13px; color: #F4E7C5;")

    def show_result(self, result: MayaDate) -> None:
        """Pinta el resultado final entregado por el convertidor."""

        self.status.setText(self.labels.get("status_success", ""))
        self.status.setStyleSheet(f"font-size: 13px; color: {SUCCESS_COLOR}; font-weight: 700;")
        self.long_count.value_label.setText(result.long_count)
        self.tzolkin.value_label.setText(result.tzolkin)
        self.haab.value_label.setText(result.haab)

    def show_error(self, message: str) -> None:
        """Presenta un error y limpia valores que ya no son confiables."""

        self.status.setText(message)
        self.status.setStyleSheet(f"font-size: 13px; color: {ERROR_COLOR}; font-weight: 700;")
        self.long_count.value_label.setText("—")
        self.tzolkin.value_label.setText("—")
        self.haab.value_label.setText("—")

    def reset(self) -> None:
        """Regresa el panel al estado inicial sin tocar los campos de entrada."""

        self.status.setText(self.labels.get("status_idle", ""))
        self.status.setStyleSheet("font-size: 13px; color: #F4E7C5;")
        self.long_count.value_label.setText("—")
        self.tzolkin.value_label.setText("—")
        self.haab.value_label.setText("—")
