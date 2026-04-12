from PySide6.QtCore import QObject, QTimer, Signal


class InactivityService(QObject):
    timed_out = Signal()

    def __init__(self, timeout_ms: int, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._timer = QTimer(self)
        self._timer.setInterval(timeout_ms)
        self._timer.timeout.connect(self.timed_out.emit)
        self._timer.start()

    def reset(self) -> None:
        self._timer.start()
