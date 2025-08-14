
from PyQt5.QtWidgets import QDialog, QVBoxLayout, QFormLayout, QComboBox, QDialogButtonBox, QLabel

class ConfigDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Configure Cell")
        self.layout = QVBoxLayout(self)

        self.form_layout = QFormLayout()
        self.measurement_type_input = QComboBox()
        self.measurement_type_input.addItems(["Voltage", "Current"])
        self.measurement_type_input.currentIndexChanged.connect(self.update_visibility)

        self.channel_input = QComboBox()
        self.channel_input.addItems([f"ai{i}" for i in range(8)])

        self.series_label = QLabel("Cell Series:")
        self.series_input = QComboBox()
        self.series_input.addItems([str(i) for i in range(1, 13)] + ["+ve"])

        self.form_layout.addRow("Measurement Type:", self.measurement_type_input)
        self.form_layout.addRow("Channel:", self.channel_input)
        self.form_layout.addRow(self.series_label, self.series_input)

        self.layout.addLayout(self.form_layout)

        self.button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.button_box.accepted.connect(self.accept)
        self.button_box.rejected.connect(self.reject)

        self.layout.addWidget(self.button_box)

        self.update_visibility(0)

    def update_visibility(self, index):
        if index == 0: # Voltage
            self.series_label.show()
            self.series_input.show()
        else: # Current
            self.series_label.hide()
            self.series_input.hide()

    def get_values(self):
        return (
            self.measurement_type_input.currentText(),
            self.channel_input.currentText(),
            self.series_input.currentText(),
        )
