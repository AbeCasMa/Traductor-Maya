from PySide6.QtCore import Qt, QMargins
from PySide6.QtGui import QKeySequence, QShortcut, QPainter, QPixmap
from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QComboBox,
    QFrame,
    QMessageBox,
    QSizePolicy,
)

from app.config import APP_TITLE, INACTIVITY_MS
from app.core.content_loader import (
    available_languages,
    get_asset_path,
    get_default_language,
    load_config,
    load_glyph_manifest,
    load_labels,
)
from app.core.date_validator import parse_date_parts, validate_partial_date_parts
from app.core.interaction_state import InteractionState
from app.core.maya_converter import convert_gregorian_to_maya
from app.services.inactivity_service import InactivityService
from app.ui.date_input_widget import DateInputWidget
from app.ui.result_panel import ResultPanel
from app.ui.symbol_stage_widget import SymbolStageWidget


class MainWindow(QWidget):
    """Ventana principal: conecta contenido, validación, conversión y UI."""

    def __init__(self) -> None:
        super().__init__()
        self.config = load_config()
        self.language = get_default_language(self.config)
        self.labels = load_labels(self.language)
        self.glyph_manifest = load_glyph_manifest(self.config)
        self.background = QPixmap(str(get_asset_path(self.config, "background")))
        self.root_layout: QVBoxLayout | None = None
        self.active_error_key: str | None = None

        app_config = self.config.get("app", {})
        self.setWindowTitle(app_config.get("title", APP_TITLE))
        self.setObjectName("mainWindow")
        self._build_ui()
        self._connect_events()
        self._apply_language()

        inactivity_ms = int(app_config.get("inactivity_ms", INACTIVITY_MS))
        self.inactivity_service = InactivityService(inactivity_ms, self)
        self.inactivity_service.timed_out.connect(self.reset_experience)

        exit_shortcut = QShortcut(QKeySequence("Esc"), self)
        exit_shortcut.activated.connect(self.close)

    def paintEvent(self, event) -> None:
        """Pinta el fondo configurado sin participar en la lógica de datos."""

        super().paintEvent(event)
        painter = QPainter(self)
        if not self.background.isNull():
            scaled = self.background.scaled(self.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
            x = (self.width() - scaled.width()) // 2
            y = (self.height() - scaled.height()) // 2
            painter.fillRect(self.rect(), Qt.black)
            painter.drawPixmap(x, y, scaled)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._update_safe_area()

    def _build_ui(self) -> None:
        """Construye la composición base sin cargar datos de negocio."""

        self.setStyleSheet(
            """
            QWidget#mainWindow {
                background: #21002C;
            }
            QLabel {
                letter-spacing: 0px;
            }
            QComboBox {
                background: rgba(42, 0, 46, 225);
                color: #F5E6BE;
                border: 1px solid #C9872C;
                border-radius: 8px;
                padding: 8px 28px 8px 12px;
                font-size: 14px;
                font-weight: 700;
            }
            QComboBox QAbstractItemView {
                background: #2A002E;
                color: #F5E6BE;
                selection-background-color: #6A2F76;
                border: 1px solid #C9872C;
            }
            """
        )

        root = QVBoxLayout(self)
        self.root_layout = root
        root.setSpacing(10)

        header = QHBoxLayout()
        header.setSpacing(18)

        brand = QVBoxLayout()
        brand.setSpacing(4)
        self.identity = QLabel(self.config.get("app", {}).get("museum_name", ""))
        self.identity.setStyleSheet("font-size: 12px; color: #F4E7C5; font-weight: 700;")
        self.title = QLabel()
        self.title.setAlignment(Qt.AlignCenter)
        self.title.setStyleSheet(
            """
            font-family: Georgia, 'Times New Roman', serif;
            font-size: 52px;
            font-weight: 900;
            color: #D8A53A;
            """
        )
        self.subtitle = QLabel()
        self.subtitle.setAlignment(Qt.AlignCenter)
        self.subtitle.setStyleSheet("font-size: 14px; color: #FFFFFF; font-weight: 600;")

        title_row = QHBoxLayout()
        title_row.addStretch(1)
        title_row.addWidget(self.title)
        title_row.addStretch(1)

        identity_row = QHBoxLayout()
        identity_row.setContentsMargins(34, 0, 0, 0)
        identity_row.addWidget(self.identity, alignment=Qt.AlignLeft)
        identity_row.addStretch(1)

        brand.addLayout(identity_row)
        brand.addLayout(title_row)
        brand.addWidget(self.subtitle, alignment=Qt.AlignCenter)

        language_box = QVBoxLayout()
        language_box.setSpacing(6)
        self.language_label = QLabel()
        self.language_label.setAlignment(Qt.AlignCenter)
        self.language_label.setStyleSheet("font-size: 12px; color: #E0AA2F; font-weight: 800;")
        self.language_selector = QComboBox()
        self.language_selector.setMinimumWidth(132)
        for code, label in available_languages().items():
            self.language_selector.addItem(label, code)
        self.clear_button = QPushButton()
        self.clear_button.setCursor(Qt.PointingHandCursor)
        self.clear_button.setMinimumHeight(34)
        self.clear_button.setStyleSheet(
            """
            QPushButton {
                background: rgba(42, 0, 46, 210);
                color: #F4E7C5;
                border: 1px solid #C9872C;
                border-radius: 8px;
                font-size: 13px;
                font-weight: 800;
                padding: 6px 14px;
            }
            QPushButton:hover {
                border-color: #F0C86A;
                color: #FFFFFF;
            }
            """
        )
        language_box.addWidget(self.language_label)
        language_box.addWidget(self.language_selector)
        language_box.addWidget(self.clear_button)

        header.addLayout(brand, 1)
        header.addLayout(language_box)

        top_body = QHBoxLayout()
        top_body.setSpacing(12)
        self.date_input = DateInputWidget()
        self.help_panel = self._build_help_panel()
        self.date_input.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        self.help_panel.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        top_body.addWidget(self.date_input, 5)
        top_body.addWidget(self.help_panel, 3)

        bottom_body = QHBoxLayout()
        bottom_body.setSpacing(12)
        # La parte inferior separa la visualización simbólica del resultado
        # textual para que ambos consuman el mismo MayaDate sin mezclarse.
        self.stage_widget = SymbolStageWidget()
        self.result_panel = ResultPanel()
        bottom_body.addWidget(self.stage_widget, 6)
        bottom_body.addWidget(self.result_panel, 5)

        root.addLayout(header)
        root.addLayout(top_body, 3)
        root.addLayout(bottom_body, 4)
        self._update_safe_area()

    def _update_safe_area(self) -> None:
        """Ajusta márgenes para mantener la UI legible en fullscreen/kiosco."""

        if self.root_layout is None:
            return
        width = max(self.width(), 1)
        height = max(self.height(), 1)
        horizontal = max(72, min(142, int(width * 0.085)))
        vertical = max(18, min(34, int(height * 0.035)))
        self.root_layout.setContentsMargins(QMargins(horizontal, vertical, horizontal, vertical))

    def _build_help_panel(self) -> QFrame:
        """Crea el bloque de ayuda textual dependiente del idioma."""

        panel = QFrame()
        panel.setStyleSheet(
            """
            QFrame {
                background: rgba(42, 0, 46, 220);
                border: 1px solid #C9872C;
                border-radius: 10px;
            }
            """
        )
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(8)

        self.help_icon = QLabel("◎")
        self.help_icon.setAlignment(Qt.AlignCenter)
        self.help_icon.setStyleSheet("font-size: 34px; color: #D8A53A; font-weight: 800;")
        self.help_title = QLabel()
        self.help_title.setAlignment(Qt.AlignCenter)
        self.help_title.setWordWrap(True)
        self.help_title.setStyleSheet("font-size: 14px; color: #E0AA2F; font-weight: 800;")
        self.help_step_1 = QLabel()
        self.help_step_2 = QLabel()
        for label in (self.help_step_1, self.help_step_2):
            label.setWordWrap(True)
            label.setStyleSheet("font-size: 13px; color: #FFFFFF; font-weight: 600;")

        layout.addWidget(self.help_icon)
        layout.addWidget(self.help_title)
        layout.addSpacing(2)
        layout.addWidget(self.help_step_1)
        layout.addWidget(self.help_step_2)
        return panel

    def _connect_events(self) -> None:
        """Conecta señales de UI con el flujo de validación y conversión."""

        self.date_input.changed.connect(self.on_date_changed)
        self.date_input.convert_requested.connect(self.on_convert_requested)
        self.clear_button.clicked.connect(self.reset_experience)
        self.language_selector.currentIndexChanged.connect(self.on_language_changed)

    def _apply_language(self) -> None:
        """Recarga labels y conserva el estado visual al cambiar ES/EN."""

        self.labels = load_labels(self.language)
        self.setWindowTitle(self.labels.get("home_title", APP_TITLE))
        self.title.setText(self.labels.get("home_title", ""))
        self.subtitle.setText(f"◆  {self.labels.get('home_subtitle', '')}  ◆")
        self.language_label.setText(self.labels.get("language_label", ""))
        self.clear_button.setText(self.labels.get("clear_button", ""))
        self.help_title.setText(self.labels.get("how_it_works_title", ""))
        self.help_step_1.setText(f"▣  {self.labels.get('how_it_works_step_1', '')}")
        self.help_step_2.setText(f"▣  {self.labels.get('how_it_works_step_2', '')}")
        self.date_input.update_labels(self.labels, self.language)
        self.stage_widget.update_labels(self.labels)
        self.stage_widget.update_glyphs(self.glyph_manifest)
        self.result_panel.update_labels(self.labels)

        index = self.language_selector.findData(self.language)
        if index >= 0 and self.language_selector.currentIndex() != index:
            # Evita disparar otro cambio de idioma mientras sincroniza el combo.
            self.language_selector.blockSignals(True)
            self.language_selector.setCurrentIndex(index)
            self.language_selector.blockSignals(False)

    def on_language_changed(self, *_args) -> None:
        """Aplica el idioma nuevo y reevalúa la fecha escrita actualmente."""

        self.language = self.language_selector.currentData()
        self._apply_language()
        self.on_date_changed(
            self.date_input.year_input.text().strip(),
            self.date_input.month_input.text().strip(),
            self.date_input.day_input.text().strip(),
        )

    def on_date_changed(self, year_text: str, month_text: str, day_text: str) -> None:
        """Valida captura parcial y convierte automáticamente cuando está completa."""

        self.inactivity_service.reset()

        ok, message = validate_partial_date_parts(year_text, month_text, day_text)
        if not ok:
            self._reset_conversion_state()
            self._show_validation_error(message)
            return

        self.active_error_key = None
        # InteractionState solo describe progreso de captura; la conversión real
        # ocurre después de parsear y validar la fecha completa.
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

        self._convert_date(year_text, month_text, day_text)

    def on_convert_requested(self, year_text: str, month_text: str, day_text: str) -> None:
        """Permite forzar conversión desde el botón con la misma ruta del core."""

        self.inactivity_service.reset()
        self._convert_date(year_text, month_text, day_text)

    def _convert_date(self, year_text: str, month_text: str, day_text: str) -> None:
        """Convierte únicamente después de parsear una fecha gregoriana válida."""

        ok, message, parsed = parse_date_parts(year_text, month_text, day_text)
        if not ok:
            self._reset_conversion_state()
            self._show_validation_error(message)
            return

        try:
            result = convert_gregorian_to_maya(parsed.year, parsed.month, parsed.day)
            self.active_error_key = None
            self.stage_widget.show_result(result)
            self.result_panel.show_result(result)
        except ValueError as error:
            self._reset_conversion_state()
            self._show_validation_error(str(error))

    def _reset_conversion_state(self) -> None:
        """Limpia únicamente las salidas derivadas de la conversión."""

        self.stage_widget.reset()
        self.result_panel.reset()

    def _show_validation_error(self, message: str) -> None:
        """Muestra errores traducidos sin repetir el mismo diálogo activo."""

        translated_message = self._translate_core_message(message)
        if self.active_error_key == message:
            return
        self.active_error_key = message

        dialog = QMessageBox(self)
        dialog.setWindowTitle(self.labels.get("validation_error_title", "Invalid date"))
        dialog.setIcon(QMessageBox.Warning)
        dialog.setText(translated_message)
        dialog.setStandardButtons(QMessageBox.Ok)
        dialog.setStyleSheet(
            """
            QMessageBox {
                background: #2A002E;
            }
            QMessageBox QLabel {
                color: #F4E7C5;
                font-size: 15px;
                font-weight: 700;
                min-width: 320px;
            }
            QMessageBox QPushButton {
                background: #D6A436;
                color: #240027;
                border: 1px solid #F0C86A;
                border-radius: 8px;
                font-size: 13px;
                font-weight: 800;
                padding: 7px 22px;
                min-width: 86px;
            }
            """
        )
        dialog.exec()

    def _translate_core_message(self, message: str) -> str:
        """Mapea mensajes estables del core a labels del idioma actual."""

        message_keys = {
            "date_required": "date_required",
            "date_numeric": "date_numeric",
            "month_invalid": "month_invalid",
            "day_invalid": "day_invalid",
            "gregorian_invalid": "gregorian_invalid",
            "Completa año, mes y día.": "date_required",
            "La fecha debe contener solo números.": "date_numeric",
            "El mes debe estar entre 1 y 12.": "month_invalid",
            "El día debe ser mayor a 0.": "day_invalid",
            "El día debe estar entre 1 y 31.": "day_invalid",
            "La fecha gregoriana no es válida.": "gregorian_invalid",
            "La fecha es anterior al inicio de la cuenta larga maya con esta correlación.": "maya_too_early",
        }
        key = message_keys.get(message)
        return self.labels.get(key, message) if key else message

    def reset_experience(self) -> None:
        """Restaura el kiosco a su estado inicial de captura."""

        self.date_input.clear_all()
        self.active_error_key = None
        self.stage_widget.reset()
        self.result_panel.reset()
        self.inactivity_service.reset()
