from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QIntValidator
from PySide6.QtWidgets import QWidget, QHBoxLayout, QLineEdit, QLabel, QVBoxLayout, QPushButton


class DateInputWidget(QWidget):
    """Formulario de captura; emite texto crudo y deja la validación al core."""

    changed = Signal(str, str, str)
    completed = Signal(str, str, str)
    convert_requested = Signal(str, str, str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.labels: dict[str, str] = {}
        self.language = "es"

        root = QVBoxLayout(self)
        root.setContentsMargins(22, 16, 22, 18)
        root.setSpacing(10)

        self.title = QLabel()
        self.title.setAlignment(Qt.AlignCenter)
        self.title.setStyleSheet("font-size: 16px; font-weight: 800; color: #E0AA2F;")

        self.subtitle = QLabel()
        self.subtitle.setAlignment(Qt.AlignCenter)
        self.subtitle.setWordWrap(True)
        self.subtitle.setStyleSheet("font-size: 12px; color: #F4E7C5;")

        self.fields = QHBoxLayout()
        self.fields.setSpacing(28)

        self.year_input = self._build_input("year", 4)
        self.month_input = self._build_input("month", 2)
        self.day_input = self._build_input("day", 2)

        self.convert_button = QPushButton()
        self.convert_button.setCursor(Qt.PointingHandCursor)
        self.convert_button.setMinimumHeight(42)
        self.convert_button.setStyleSheet(
            """
            QPushButton {
                background: #D6A436;
                color: #240027;
                border: 1px solid #F0C86A;
                border-radius: 8px;
                font-size: 14px;
                font-weight: 800;
                padding: 10px 26px;
            }
            QPushButton:hover {
                background: #E6B84B;
            }
            QPushButton:pressed {
                background: #B98220;
            }
            """
        )

        root.addWidget(self.title)
        root.addWidget(self.subtitle)
        root.addLayout(self.fields)
        root.addWidget(self.convert_button, alignment=Qt.AlignCenter)

        for field in (self.year_input, self.month_input, self.day_input):
            field.textChanged.connect(self._emit_changed)
            field.textChanged.connect(self._advance_focus)
        self.convert_button.clicked.connect(self._emit_convert_requested)

        self.setStyleSheet(
            """
            DateInputWidget {
                background: rgba(42, 0, 46, 220);
                border: 1px solid #C9872C;
                border-radius: 10px;
            }
            """
        )

    def _build_input(self, name: str, max_length: int) -> QLineEdit:
        """Crea un campo numérico con metadatos usados al reordenar la fecha."""

        container = QWidget(self)
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        label = QLabel()
        label.setAlignment(Qt.AlignCenter)
        label.setStyleSheet("font-size: 13px; color: #E0AA2F; font-weight: 800;")

        input_field = QLineEdit()
        input_field.setAlignment(Qt.AlignCenter)
        input_field.setMaxLength(max_length)
        if name == "year":
            input_field.setValidator(QIntValidator(0, 9999))
        else:
            input_field.setValidator(QIntValidator(0, 99))
        input_field.setMinimumHeight(44)
        input_field.setMinimumWidth(96)
        input_field.setStyleSheet(
            """
            QLineEdit {
                background: rgba(38, 0, 45, 235);
                border: 1px solid #C9872C;
                border-radius: 8px;
                color: #FFFFFF;
                font-size: 21px;
                font-weight: 700;
                padding: 8px 12px;
            }
            QLineEdit:focus {
                border-color: #F0C86A;
                background: rgba(55, 0, 62, 245);
            }
            """
        )
        input_field.field_name = name
        input_field.field_label = label
        input_field.field_container = container

        layout.addWidget(label)
        layout.addWidget(input_field)
        return input_field

    def update_labels(self, labels: dict[str, str], language: str) -> None:
        """Actualiza textos visibles y reordena campos según el idioma."""

        self.labels = labels
        self.language = language
        self.title.setText(labels.get("input_title", ""))
        self.subtitle.setText(labels.get("input_subtitle", ""))
        self.convert_button.setText(labels.get("convert_button", ""))
        self.year_input.field_label.setText(labels.get("year_label", "Year"))
        self.month_input.field_label.setText(labels.get("month_label", "Month"))
        self.day_input.field_label.setText(labels.get("day_label", "Day"))
        self.year_input.setPlaceholderText(labels.get("year_placeholder", "YYYY"))
        self.month_input.setPlaceholderText(labels.get("month_placeholder", "MM"))
        self.day_input.setPlaceholderText(labels.get("day_placeholder", "DD"))
        self._rebuild_field_order()

    def _ordered_inputs(self) -> list[QLineEdit]:
        """Define el orden visual y de avance de foco por convención regional."""

        if self.language == "en":
            return [self.month_input, self.day_input, self.year_input]
        return [self.day_input, self.month_input, self.year_input]

    def _rebuild_field_order(self) -> None:
        """Reconstruye el layout sin recrear campos ni perder su contenido."""

        while self.fields.count():
            self.fields.takeAt(0)
        for field in self._ordered_inputs():
            self.fields.addWidget(field.field_container, 1)

    def _advance_focus(self) -> None:
        """Mueve el foco al siguiente campo cuando el actual llegó a su largo."""

        ordered_inputs = self._ordered_inputs()
        for index, field in enumerate(ordered_inputs[:-1]):
            if field.hasFocus() and len(field.text()) == field.maxLength():
                ordered_inputs[index + 1].setFocus()
                return

    def _emit_changed(self) -> None:
        """Notifica cambios progresivos para previsualizar y validar en vivo."""

        year = self.year_input.text().strip()
        month = self.month_input.text().strip()
        day = self.day_input.text().strip()
        self.changed.emit(year, month, day)
        if len(year) == 4 and len(month) >= 1 and len(day) >= 1:
            self.completed.emit(year, month, day)

    def _emit_convert_requested(self) -> None:
        """Envía la fecha actual cuando el usuario pulsa convertir."""

        self.convert_requested.emit(
            self.year_input.text().strip(),
            self.month_input.text().strip(),
            self.day_input.text().strip(),
        )

    def clear_all(self) -> None:
        """Limpia la captura y regresa el foco al primer campo visible."""

        self.year_input.clear()
        self.month_input.clear()
        self.day_input.clear()
        self._ordered_inputs()[0].setFocus()
