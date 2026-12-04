from PySide6 import QtWidgets


class Ui_MainWindow:
    def setupUi(self, MainWindow):
        MainWindow.setWindowTitle("Morse-ontvanger")
        MainWindow.resize(600, 360)

        self.centralwidget = QtWidgets.QWidget(MainWindow)
        MainWindow.setCentralWidget(self.centralwidget)
        layout = QtWidgets.QVBoxLayout(self.centralwidget)

        self.ontvangen_tekst = QtWidgets.QPlainTextEdit(self.centralwidget)
        self.ontvangen_tekst.setReadOnly(True)
        self.ontvangen_tekst.setPlaceholderText(
            "Ontvangen morse verschijnt hier als tekst"
        )
        layout.addWidget(self.ontvangen_tekst)

        instellingen = QtWidgets.QHBoxLayout()
        poort_label = QtWidgets.QLabel("Arduino-poort")
        instellingen.addWidget(poort_label)
        self.arduino_select = QtWidgets.QComboBox(self.centralwidget)
        self.arduino_select.setEditable(True)
        instellingen.addWidget(self.arduino_select, 1)

        self.aan_uit_button = QtWidgets.QPushButton(
            "Zet aan", self.centralwidget
        )
        instellingen.addWidget(self.aan_uit_button)
        layout.addLayout(instellingen)

        self.statusbar = QtWidgets.QStatusBar(MainWindow)
        MainWindow.setStatusBar(self.statusbar)
