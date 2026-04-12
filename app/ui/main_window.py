from PySide6.QtCore import Qt
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout, QHBoxLayout, QPushButton, QMessageBox

from app.config import APP_TITLE, CARD_COLOR, INACTIVITY_MS, MUSEUM_NAME, MUTED_TEXT_COLOR, PRIMARY_COLOR, PRIMARY_DARK, SURFACE_COLOR, TEXT_COLOR
from app.core.date_validator import parse_date_parts
from app.core.interaction_state import InteractionState
from app.core.maya_converter import convert_gregorian_to_maya
from app.services.inactivity_service import InactivityService
from app.ui.date_input_widget import DateInputWidget
from app.ui.result_panel import ResultPanel
from app.ui.symbol_stage_widget import SymbolStageWidget


class MainWindow(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(APP_TITLE)
        self.setObjectName("mainWindow")
        self._build_ui()
        self._connect_events()

        self.inactivity_service = InactivityService(INACTIVITY_MS, self)
        self.inactivity_service.timed_out.connect(self.reset_experience)

        exit_shortcut = QShortcut(QKeySequence("Esc"), self)
        exit_shortcut.activated.connect(self.close)

    def _build_ui(self) -> None:
        self.setStyleSheet(
            f"""
            QWidget#mainWindow {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {PRIMARY_DARK}, stop:1 {PRIMARY_COLOR});
            }}
            """
        )

        root = QVBoxLayout(self)
        root.setContentsMargins(40, 32, 40, 32)
        root.setSpacing(22)

        header = QVBoxLayout()
        museum = QLabel(MUSEUM_NAME)
        museum.setStyleSheet("font-size: 15px; color: #E9DAF8; font-weight: 600;")
        title = QLabel(APP_TITLE)
        title.setStyleSheet("font-size: 36px; color: white; font-weight: 800;")
        subtitle = QLabel("MVP interactivo para captura de fecha y visualización progresiva")
        subtitle.setStyleSheet("font-size: 16px; color: #E9DAF8;")
        header.addWidget(museum)
        header.addWidget(title)
        header.addWidget(subtitle)

        body = QHBoxLayout()
        body.setSpacing(22)

        left = QVBoxLayout()
        left.setSpacing(18)
        right = QVBoxLayout()
        right.setSpacing(18)

        self.date_input = DateInputWidget()
        self.stage_widget = SymbolStageWidget()
        self.result_panel = ResultPanel()

        tip_card = QLabel(
            "Flujo demo: escribe año, mes y día. Cada bloque responde visualmente y al final se muestra el resultado maya."
        )
        tip_card.setWordWrap(True)
        tip_card.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        tip_card.setStyleSheet(
            f"background: {CARD_COLOR}; color: {MUTED_TEXT_COLOR}; border-radius: 22px; padding: 18px; font-size: 14px;"
        )

        self.clear_button = QPushButton("Limpiar")
        self.clear_button.setFixedHeight(52)
        self.clear_button.setStyleSheet(
            f"""
            QPushButton {{
                background: white;
                color: {PRIMARY_COLOR};
                border: 2px solid #D9C9EA;
                border-radius: 16px;
                font-size: 16px;
                font-weight: 700;
                padding: 10px 18px;
            }}
            QPushButton:hover {{
                border-color: {PRIMARY_COLOR};
            }}
            """
        )

        left.addWidget(self.date_input)
        left.addWidget(self.stage_widget)
        left.addWidget(tip_card)
        left.addWidget(self.clear_button, alignment=Qt.AlignLeft)

        right.addWidget(self.result_panel)
        right.addStretch(1)

        body.addLayout(left, 3)
        body.addLayout(right, 2)

        footer = QLabel("Presiona Esc para salir del modo pantalla completa durante pruebas.")
        footer.setStyleSheet("font-size: 13px; color: #E9DAF8;")

        root.addLayout(header)
        root.addLayout(body, 1)
        root.addWidget(footer)

    def _connect_events(self) -> None:
        self.date_input.changed.connect(self.on_date_changed)
        self.clear_button.clicked.connect(self.reset_experience)

    def on_date_changed(self, year_text: str, month_text: str, day_text: str) -> None:
        self.inactivity_service.reset()
        state = InteractionState(
            year_complete=len(year_text) == 4,
            month_complete=len(month_text) >= 1,
            day_complete=len(day_text) >= 1,
        )
        self.stage_widget.update_state(state)
        self.result_panel.show_preview(state.completed_steps)

        if not (year_text and month_text and day_text):
            self.result_panel.reset()
            return

        ok, message, parsed = parse_date_parts(year_text, month_text, day_text)
        if not ok:
            self.result_panel.show_error(message)
            return

        try:
            result = convert_gregorian_to_maya(parsed.year, parsed.month, parsed.day)
            self.result_panel.show_result(result)
        except ValueError as error:
            self.result_panel.show_error(str(error))

    def reset_experience(self) -> None:
        self.date_input.clear_all()
        self.stage_widget.reset()
        self.result_panel.reset()
        self.inactivity_service.reset()
