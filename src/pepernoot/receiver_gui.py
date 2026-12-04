"""Qt-interface voor het morse-experiment."""

import sys
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from queue import Queue
from threading import Event

from PySide6 import QtWidgets
from PySide6.QtCore import QTimer, Slot

from .arduino_device import list_resources
from .receiver import MorseExperiment
from .ui_mainwindow import Ui_MainWindow


class UserInterface(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        self.berichten = Queue()
        self.stop_signaal = Event()
        self.sluiten = False
        self.ontvanger_aan = False

        klik = self.ui.aan_uit_button.clicked
        klik.connect(self.aan_uit_button_clicked)
        self.ui.aan_uit_button.setEnabled(False)
        self.ui.statusbar.showMessage("Arduino-poorten zoeken…")

        self.achtergrond = ThreadPoolExecutor(max_workers=1)
        self.taak = self.achtergrond.submit(self.zoek_poorten)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.verwerk_berichten)
        self.timer.start(50)

    def zoek_poorten(self):
        poorten = []
        alle_poorten = list_resources()
        for poort in alle_poorten:
            if poort.startswith("ASRL"):
                poorten.append(poort)
        return poorten

    @Slot()
    def aan_uit_button_clicked(self):
        if self.ontvanger_aan:
            self.stop()
        else:
            self.start()

    def start(self):
        poort = self.ui.arduino_select.currentText()
        poort = poort.strip()
        if not poort:
            self.ui.statusbar.showMessage("Kies eerst de Arduino-poort.")
            return

        self.ui.ontvangen_tekst.clear()
        self.stop_signaal.clear()
        self.ontvanger_aan = True
        self.ui.aan_uit_button.setText("Zet uit")
        self.ui.arduino_select.setEnabled(False)
        self.ui.statusbar.showMessage("Verbinding maken…")

        self.taak = self.achtergrond.submit(self.luister, poort)

    def luister(self, poort):
        experiment = MorseExperiment(poort)
        arduino = experiment.connect
        with closing(arduino):
            arduino.device.timeout = 500
            self.berichten.put(("luistert", None))
            experiment.lees_morse(
                toon=self.stuur_teken,
                stop=self.stop_signaal,
            )

    def stuur_teken(self, teken):
        self.berichten.put(("teken", teken))

    def stop(self):
        self.stop_signaal.set()
        self.ui.aan_uit_button.setEnabled(False)
        self.ui.statusbar.showMessage("Bezig met stoppen…")

    def closeEvent(self, event):
        if self.taak is not None:
            if not self.taak.done():
                self.sluiten = True
                self.stop()
                event.ignore()
                return

        self.timer.stop()
        self.achtergrond.shutdown(wait=False)
        super().closeEvent(event)

    @Slot()
    def verwerk_berichten(self):
        # Alleen de GUI haalt berichten uit de wachtrij.
        while not self.berichten.empty():
            soort, waarde = self.berichten.get()
            if soort == "teken":
                self.ui.ontvangen_tekst.insertPlainText(waarde)
            elif not self.stop_signaal.is_set():
                self.ui.statusbar.showMessage("Ontvanger luistert…")

        if self.taak is None:
            return
        if not self.taak.done():
            return

        if self.sluiten:
            self.close()
            return

        taak = self.taak
        self.taak = None
        fout = taak.exception()

        if self.ontvanger_aan:
            self.ontvanger_aan = False
            self.ui.aan_uit_button.setText("Zet aan")
            self.ui.aan_uit_button.setEnabled(True)
            self.ui.arduino_select.setEnabled(True)

            melding = "Ontvanger uit."
            if fout is not None:
                if not self.stop_signaal.is_set():
                    melding = f"Arduino-fout: {fout}"
            self.ui.statusbar.showMessage(melding)
        elif fout is not None:
            self.toon_poorten([])
            self.ui.statusbar.showMessage(str(fout))
        else:
            poorten = taak.result()
            self.toon_poorten(poorten)

    def toon_poorten(self, poorten):
        self.ui.arduino_select.addItems(poorten)

        usb_poort = ""
        for poort in poorten:
            if "usbmodem" in poort:
                usb_poort = poort
                break

        self.ui.arduino_select.setCurrentText(usb_poort)
        self.ui.aan_uit_button.setEnabled(True)
        melding = "Kies de Arduino-poort en klik op Zet aan."
        self.ui.statusbar.showMessage(melding)


def main():
    app = QtWidgets.QApplication(sys.argv)
    ui = UserInterface()
    ui.show()
    afsluitcode = app.exec()
    sys.exit(afsluitcode)


if __name__ == "__main__":
    main()
