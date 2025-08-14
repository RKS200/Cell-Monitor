
import pandas as pd
import json

class Recorder:
    def __init__(self, filepath, channels, series, offsets, measurement_types):
        self.filepath = filepath
        self.channels = channels
        self.series = series
        self.offsets = offsets
        self.measurement_types = measurement_types
        self.file_handler = open(self.filepath, 'w')
        self.write_header()

    def write_header(self):
        metadata = {
            "channels": self.channels,
            "series": self.series,
            "offsets": self.offsets,
            "measurement_types": self.measurement_types
        }
        self.file_handler.write(json.dumps(metadata) + '\n')
        header = ",".join(self.channels) + '\n'
        self.file_handler.write(header)

    def add_data(self, data):
        values = [str(data.get(ch, [''])[0]) for ch in self.channels]
        line = ",".join(values) + '\n'
        self.file_handler.write(line)
        self.file_handler.flush()

    def close(self):
        self.file_handler.close()
