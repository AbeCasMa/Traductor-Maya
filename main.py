import sys
from PySide6.QtWidgets import QApplication
from app.ui.main_window import MainWindow


def main() -> None:
    app = QApplication(sys.argv)
    app.setApplicationName("Traductor de Fechas Gregorianas a Maya")
    window = MainWindow()
    configured_fullscreen = window.content.config.get("kiosk", {}).get("fullscreen", True)
    fullscreen = configured_fullscreen if isinstance(configured_fullscreen, bool) else True
    if fullscreen:
        window.showFullScreen()
    else:
        window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
