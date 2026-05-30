import sys
from PySide6.QtWidgets import QApplication
from app.core.content_loader import load_config
from app.ui.main_window import MainWindow


def main() -> None:
    app = QApplication(sys.argv)
    app.setApplicationName("Traductor de Fechas Gregorianas a Maya")
    window = MainWindow()
    config = load_config()
    fullscreen = bool(config.get("app", {}).get("fullscreen", True))
    if "--windowed" in sys.argv or "--dev" in sys.argv:
        fullscreen = False
    if fullscreen:
        window.showFullScreen()
    else:
        window.resize(1280, 720)
        window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
