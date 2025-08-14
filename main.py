
import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QGridLayout, QVBoxLayout, QPushButton, QFileDialog, QStatusBar, QComboBox, QLabel, QToolBar, QAction, QMessageBox
from PyQt5.QtCore import QThread, pyqtSignal
from PyQt5.QtGui import QIcon
import pyqtgraph as pg
from config_dialog import ConfigDialog
from calibration_dialog import CalibrationDialog
try:
    import nidaqmx
    from daq import DAQThread, SimulatedDAQThread
    NIDAQMX_INSTALLED = True
except ImportError:
    from daq import SimulatedDAQThread
    NIDAQMX_INSTALLED = False
from recorder import Recorder
from reviewer import ReviewWindow
import time
import numpy as np

class CalibrationThread(QThread):
    progress = pyqtSignal(int)
    finished = pyqtSignal(float)

    def __init__(self, channel, device):
        super().__init__()
        self.channel = channel
        self.device = device

    def run(self):
        data = []
        with nidaqmx.Task() as task:
            task.ai_channels.add_ai_voltage_chan(f"{self.device}/{self.channel}")
            for i in range(60):
                data.append(task.read(number_of_samples_per_channel=1)[0])
                self.progress.emit(i + 1)
                time.sleep(1)
        offset = np.mean(data)
        self.finished.emit(offset)

class CellWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.layout = QVBoxLayout(self)
        self.plot_widget = pg.PlotWidget()
        self.config_button = QPushButton("Config")
        self.layout.addWidget(self.plot_widget)
        self.layout.addWidget(self.config_button)
        self.config_button.clicked.connect(self.show_config_dialog)
        self.channel = None
        self.series = None
        self.measurement_type = "Voltage"
        self.offset = 0.0
        self.data = []
        self.plot = self.plot_widget.plot()

    def show_config_dialog(self):
        dialog = ConfigDialog(self)
        if dialog.exec_():
            self.measurement_type, self.channel, self.series = dialog.get_values()
            if self.measurement_type == "Current":
                self.parent.run_calibration(self)
            else:
                self.plot_widget.setTitle(f"Channel: {self.channel}, Series: {self.series}")

    def add_data(self, value):
        self.data.append(value)
        self.plot.setData(self.data)

    def reset_data(self):
        self.data = []
        self.plot.setData(self.data)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Cell Monitor")
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QGridLayout(self.central_widget)

        self.cells = []
        for i in range(4):
            for j in range(2):
                cell = CellWidget(self)
                self.layout.addWidget(cell, i, j)
                self.cells.append(cell)

        self.setup_toolbar()

        self.daq_thread = None
        self.recorder = None
        self.review_window = None

        self.setup_status_bar()

    def setup_toolbar(self):
        self.toolbar = QToolBar("Main Toolbar")
        self.addToolBar(self.toolbar)

        self.start_action = QAction("Start Recording", self)
        self.start_action.triggered.connect(self.start_recording)
        self.toolbar.addAction(self.start_action)

        self.stop_action = QAction("Stop Recording", self)
        self.stop_action.triggered.connect(self.stop_recording)
        self.toolbar.addAction(self.stop_action)
        self.stop_action.setEnabled(False)

        self.review_action = QAction("Review Data", self)
        self.review_action.triggered.connect(self.review_data)
        self.toolbar.addAction(self.review_action)

    def setup_status_bar(self):
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)

        self.device_selector = QComboBox()
        self.status_bar.addPermanentWidget(self.device_selector)

        self.nidaqmx_status = QLabel()
        self.status_bar.addPermanentWidget(self.nidaqmx_status)

        if NIDAQMX_INSTALLED:
            self.nidaqmx_status.setText("nidaqmx: Installed")
            try:
                devices = nidaqmx.system.System.local().devices
                self.device_selector.addItems([device.name for device in devices])
            except Exception as e:
                self.device_selector.addItem("No devices found")
                print(e)
        else:
            self.nidaqmx_status.setText("nidaqmx: Not Installed")
            self.device_selector.addItem("Simulated")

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

    def run_calibration(self, cell_widget):
        calibration_dialog = CalibrationDialog(self)
        device = self.device_selector.currentText()
        self.calibration_thread = CalibrationThread(cell_widget.channel, device)
        self.calibration_thread.progress.connect(calibration_dialog.progress_bar.setValue)
        self.calibration_thread.finished.connect(lambda offset: self.finish_calibration(cell_widget, offset, calibration_dialog))
        self.calibration_thread.start()
        calibration_dialog.exec_()

    def finish_calibration(self, cell_widget, offset, dialog):
        cell_widget.offset = offset
        dialog.close()
        QMessageBox.information(self, "Calibration Complete", f"Offset: {offset:.4f}")
        cell_widget.plot_widget.setTitle(f"Channel: {cell_widget.channel}, Type: Current, Offset: {offset:.4f}")

    def start_recording(self):
        if self.daq_thread and self.daq_thread.isRunning():
            QMessageBox.warning(self, "Recording in Progress", "A recording is already in progress. Please stop it first.")
            return

        for cell in self.cells:
            cell.reset_data()
            cell.config_button.setEnabled(False)

        self.start_action.setEnabled(False)
        self.review_action.setEnabled(False)
        self.stop_action.setEnabled(True)
        self.device_selector.setEnabled(False)

        channels = [cell.channel for cell in self.cells if cell.channel]
        if not channels:
            QMessageBox.warning(self, "No Channels Configured", "Please configure at least one channel before starting recording.")
            self.stop_recording()
            return

        filepath, _ = QFileDialog.getSaveFileName(self, "Save File", "", "CSV Files (*.csv)")
        if not filepath:
            self.stop_recording()
            return

        series = {cell.channel: cell.series for cell in self.cells if cell.channel and cell.measurement_type == "Voltage"}
        offsets = {cell.channel: cell.offset for cell in self.cells if cell.channel and cell.measurement_type == "Current"}
        measurement_types = {cell.channel: cell.measurement_type for cell in self.cells if cell.channel}
        device = self.device_selector.currentText()

        if NIDAQMX_INSTALLED and device != "No devices found":
            self.daq_thread = DAQThread(channels, device)
        else:
            self.daq_thread = SimulatedDAQThread(channels, device)

        self.recorder = Recorder(filepath, channels, series, offsets, measurement_types)
        self.daq_thread.data_ready.connect(self.update_data)
        self.daq_thread.start()

    def stop_recording(self):
        if self.daq_thread:
            self.daq_thread.stop()
            self.daq_thread.wait()
            self.daq_thread = None
        if self.recorder:
            self.recorder.close()

        for cell in self.cells:
            cell.config_button.setEnabled(True)

        self.start_action.setEnabled(True)
        self.review_action.setEnabled(True)
        self.stop_action.setEnabled(False)
        self.device_selector.setEnabled(True)

    def update_data(self, data):
        self.recorder.add_data(data)
        for cell in self.cells:
            if cell.channel in data:
                raw_value = data[cell.channel][0]
                if cell.measurement_type == "Voltage":
                    factor = self.get_multiplication_factor(cell.series)
                    display_value = raw_value * factor
                else: # Current
                    display_value = (raw_value - cell.offset) * 10
                cell.add_data(display_value)

    def review_data(self):
        self.review_window = ReviewWindow()
        self.review_window.show()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setWindowIcon(QIcon('battery.png'))
    mainWin = MainWindow()
    mainWin.show()   # <-- use mainWin, not window
    sys.exit(app.exec_())
