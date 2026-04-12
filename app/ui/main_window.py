from PySide6.QtCore import Qt
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout, QHBoxLayout, QPushButton

from app.config import APP_TITLE, CARD_COLOR, INACTIVITY_MS, MUTED_TEXT_COLOR, PRIMARY_COLOR, PRIMARY_DARK
from app.core.content_loader import (
    get_error_message,
    get_glyph_mode_content,
    get_text,
    load_content,
    resolve_glyph_mode,
)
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
        self.content = load_content()
        self.labels = self.content.labels
        self.glyph_mode = resolve_glyph_mode(self.content.config, self.content.glyph_manifest)
        self.glyph_content = get_glyph_mode_content(self.content.glyph_manifest, self.glyph_mode)
        window_title = self.content.config.get("app", {}).get("title", APP_TITLE)
        self.setWindowTitle(window_title if isinstance(window_title, str) else APP_TITLE)
        self.setObjectName("mainWindow")
        self._build_ui()
        self._connect_events()

        configured_inactivity_ms = self.content.config.get("kiosk", {}).get("inactivity_ms", INACTIVITY_MS)
        inactivity_ms = (
            configured_inactivity_ms if isinstance(configured_inactivity_ms, int) else INACTIVITY_MS
        )
        self.inactivity_service = InactivityService(inactivity_ms, self)
        self.inactivity_service.timed_out.connect(self.reset_experience)

        configured_exit_key = self.content.config.get("kiosk", {}).get("exit_shortcut", "Esc")
        exit_key = configured_exit_key if isinstance(configured_exit_key, str) else "Esc"
        exit_shortcut = QShortcut(QKeySequence(exit_key), self)
        exit_shortcut.activated.connect(self.close)

        if self.content.errors:
            for error in self.content.errors:
                print(error)
            self.result_panel.show_error(get_error_message(self.labels, "content_load"))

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
        museum = QLabel(get_text(self.labels, "app", "museum_name"))
        museum.setStyleSheet("font-size: 15px; color: #E9DAF8; font-weight: 600;")
        title = QLabel(get_text(self.labels, "app", "main_title"))
        title.setStyleSheet("font-size: 36px; color: white; font-weight: 800;")
        subtitle = QLabel(get_text(self.labels, "app", "intro_text"))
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

        self.date_input = DateInputWidget(self.labels)
        self.stage_widget = SymbolStageWidget(self.glyph_content, self.glyph_mode)
        self.result_panel = ResultPanel(self.labels)

        tip_card = QLabel(get_text(self.labels, "app", "tip_text"))
        tip_card.setWordWrap(True)
        tip_card.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        tip_card.setStyleSheet(
            f"background: {CARD_COLOR}; color: {MUTED_TEXT_COLOR}; border-radius: 22px; padding: 18px; font-size: 14px;"
        )

        self.convert_button = QPushButton(get_text(self.labels, "actions", "convert"))
        self.convert_button.setFixedHeight(52)
        self.convert_button.setStyleSheet(
            f"""
            QPushButton {{
                background: {PRIMARY_COLOR};
                color: white;
                border: 2px solid {PRIMARY_COLOR};
                border-radius: 16px;
                font-size: 16px;
                font-weight: 700;
                padding: 10px 18px;
            }}
            QPushButton:hover {{
                background: {PRIMARY_DARK};
                border-color: {PRIMARY_DARK};
            }}
            """
        )

        self.clear_button = QPushButton(get_text(self.labels, "actions", "clear"))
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
        actions = QHBoxLayout()
        actions.setSpacing(12)
        actions.addWidget(self.convert_button)
        actions.addWidget(self.clear_button)
        actions.addStretch(1)
        left.addLayout(actions)

        right.addWidget(self.result_panel)
        right.addStretch(1)

        body.addLayout(left, 3)
        body.addLayout(right, 2)

        footer = QLabel(get_text(self.labels, "app", "footer_text"))
        footer.setStyleSheet("font-size: 13px; color: #E9DAF8;")

        root.addLayout(header)
        root.addLayout(body, 1)
        root.addWidget(footer)

    def _connect_events(self) -> None:
        self.date_input.changed.connect(self.on_date_changed)
        self.convert_button.clicked.connect(self.on_convert_requested)
        self.clear_button.clicked.connect(self.reset_experience)

    def on_date_changed(self, year_text: str, month_text: str, day_text: str) -> None:
        self.inactivity_service.reset()
        self._update_progress(year_text, month_text, day_text)

        if not (year_text or month_text or day_text):
            self.result_panel.reset()
            return

        if not (year_text and month_text and day_text):
            return

        self._convert_and_show_result(year_text, month_text, day_text)

    def on_convert_requested(self) -> None:
        self.inactivity_service.reset()
        year_text, month_text, day_text = self.date_input.current_values()
        self._update_progress(year_text, month_text, day_text)
        self._convert_and_show_result(year_text, month_text, day_text)

    def _update_progress(self, year_text: str, month_text: str, day_text: str) -> None:
        state = InteractionState(
            year_complete=len(year_text) == 4,
            month_complete=len(month_text) >= 1,
            day_complete=len(day_text) >= 1,
        )
        self.stage_widget.update_state(state)
        self.result_panel.show_preview(state.completed_steps)

    def _convert_and_show_result(self, year_text: str, month_text: str, day_text: str) -> None:
        ok, message_key, parsed = parse_date_parts(year_text, month_text, day_text)
        if not ok:
            self.result_panel.show_error(get_error_message(self.labels, message_key))
            return

        try:
            result = convert_gregorian_to_maya(parsed.year, parsed.month, parsed.day)
            self.result_panel.show_result(result)
        except ValueError as error:
            self.result_panel.show_error(get_error_message(self.labels, "before_long_count") or str(error))

    def reset_experience(self) -> None:
        self.date_input.clear_all()
        self.stage_widget.reset()
        self.result_panel.reset()
        self.inactivity_service.reset()
