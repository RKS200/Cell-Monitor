from PyQt5.QtWidgets import QDialog, QVBoxLayout, QProgressBar, QLabel
from PyQt5.QtCore import Qt

class CalibrationDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Calibrating...")
        self.layout = QVBoxLayout(self)
        self.setModal(True)

        self.message = QLabel("Please remove any load from the current sensor. Calibration will begin shortly.")
        self.message.setAlignment(Qt.AlignCenter)
        self.layout.addWidget(self.message)

        self.progress_bar = QProgressBar()
        self.layout.addWidget(self.progress_bar)
