
import sys
import json
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QGridLayout, QVBoxLayout, QPushButton, QFileDialog
import pyqtgraph as pg
import pandas as pd

class ReviewCell(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout = QVBoxLayout(self)
        self.plot_widget = pg.PlotWidget()
        self.layout.addWidget(self.plot_widget)

    def plot_data(self, data, title):
        self.plot_widget.plot(data)
        self.plot_widget.setTitle(title)

class ReviewWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Review Data")
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QGridLayout(self.central_widget)

        self.cells = []
        for i in range(4):
            for j in range(2):
                cell = ReviewCell()
                self.layout.addWidget(cell, i, j)
                self.cells.append(cell)

        self.open_button = QPushButton("Open CSV")
        self.layout.addWidget(self.open_button, 4, 0, 1, 2)
        self.open_button.clicked.connect(self.open_csv)

    def get_multiplication_factor(self, series):
        if series in ['1', '2']:
            return 1.1
        elif series in ['3', '4']:
            return 2.0
        elif series in ['5', '6']:
            return 3.0
        elif series == '+ve':
            return 6.0
        else:
            return 5.0

    def open_csv(self):
        filepath, _ = QFileDialog.getOpenFileName(self, "Open File", "", "CSV Files (*.csv)")
        if not filepath:
            return

        with open(filepath, 'r') as f:
            metadata_line = f.readline()
            metadata = json.loads(metadata_line)

        df = pd.read_csv(filepath, skiprows=1)
        channels = metadata['channels']
        series = metadata['series']
        offsets = metadata['offsets']
        measurement_types = metadata['measurement_types']

        for i, channel in enumerate(channels):
            if i < len(self.cells):
                if measurement_types[channel] == "Voltage":
                    factor = self.get_multiplication_factor(series[channel])
                    display_data = df[channel] * factor
                    title = f"Channel: {channel}, Series: {series[channel]}"
                else: # Current
                    offset = offsets[channel]
                    display_data = (df[channel] - offset) * 10
                    title = f"Channel: {channel}, Type: Current, Offset: {offset:.4f}"
                self.cells[i].plot_data(display_data, title)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ReviewWindow()
    window.show()
    sys.exit(app.exec_())
