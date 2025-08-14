
import nidaqmx
import numpy as np
from PyQt5.QtCore import QThread, pyqtSignal
import time

class DAQThread(QThread):
    data_ready = pyqtSignal(dict)

    def __init__(self, channels, device):
        super().__init__()
        self.channels = channels
        self.device = device
        self.running = False

    def run(self):
        self.running = True
        with nidaqmx.Task() as task:
            for channel in self.channels:
                task.ai_channels.add_ai_voltage_chan(f"{self.device}/{channel}")

            while self.running:
                data = task.read(number_of_samples_per_channel=1)
                if len(self.channels) == 1:
                    data = [data]
                data_dict = {channel: value for channel, value in zip(self.channels, data)}
                self.data_ready.emit(data_dict)
                time.sleep(1)

    def stop(self):
        self.running = False

# For development without actual hardware
class SimulatedDAQThread(QThread):
    data_ready = pyqtSignal(dict)

    def __init__(self, channels, device):
        super().__init__()
        self.channels = channels
        self.device = device # Ignored
        self.running = False

    def run(self):
        self.running = True
        while self.running:
            data = np.random.rand(len(self.channels))
            data_dict = {channel: [value] for channel, value in zip(self.channels, data)}
            self.data_ready.emit(data_dict)
            time.sleep(1)

    def stop(self):
        self.running = False
