import math
import tkinter as tk
from queue import Empty, Queue
from threading import Event, Thread
from time import monotonic
from tkinter import ttk

from .arduino_device import list_resources
from .receiver import MorseExperiment


class ReceiverVenster:
    def __init__(self, venster):
        self.venster = venster
        self.berichten = Queue()
        self.stop_signaal = Event()
        self.eindtijd = None
        self.sluiten = False

        venster.title("Morse-ontvanger")
        venster.protocol("WM_DELETE_WINDOW", self.sluit)
        venster.columnconfigure(0, weight=1)
        venster.rowconfigure(0, weight=1)

        paneel = ttk.Frame(venster, padding=16)
        paneel.grid(sticky="nsew")
        paneel.columnconfigure(1, weight=1)
        paneel.rowconfigure(4, weight=1)

        ttk.Label(paneel, text="Arduino-poort").grid(row=0, column=0, sticky="w")
        self.poort = ttk.Combobox(paneel, width=34)
        self.poort.grid(row=0, column=1, columnspan=2, sticky="ew", padx=(8, 0))

        ttk.Label(paneel, text="Luistertijd (seconden)").grid(row=1, column=0, sticky="w")
        self.tijd = ttk.Entry(paneel, width=10)
        self.tijd.insert(0, "20")
        self.tijd.grid(row=1, column=1, sticky="w", padx=8, pady=8)

        self.startknop = ttk.Button(paneel, text="Start", command=self.start, state="disabled")
        self.startknop.grid(row=2, column=0, sticky="w")
        self.stopknop = ttk.Button(paneel, text="Stop", command=self.stop, state="disabled")
        self.stopknop.grid(row=2, column=1, sticky="w")

        self.status = tk.StringVar(value="Arduino-poorten zoeken…")
        ttk.Label(paneel, textvariable=self.status, wraplength=480).grid(
            row=3, column=0, columnspan=3, sticky="w", pady=8
        )
        self.uitvoer = tk.Text(paneel, width=48, height=8, wrap="word", state="disabled")
        self.uitvoer.grid(row=4, column=0, columnspan=3, sticky="nsew")

        self.taak = Thread(target=self.zoek_poorten, daemon=True)
        self.taak.start()
        self.venster.after(50, self.verwerk_berichten)

    def zoek_poorten(self):
        try:
            poorten = [poort for poort in list_resources() if poort.startswith("ASRL")]
            self.berichten.put(("poorten", poorten))
        except Exception as fout:
            self.berichten.put(("poorten", []))
            self.berichten.put(("status", str(fout)))

    def start(self):
        poort = self.poort.get().strip()
        try:
            seconden = float(self.tijd.get().replace(",", "."))
        except ValueError:
            seconden = 0
        if not poort or not math.isfinite(seconden) or seconden <= 0:
            self.status.set("Kies een poort en voer een luistertijd groter dan nul in.")
            return

        self.uitvoer.configure(state="normal")
        self.uitvoer.delete("1.0", "end")
        self.uitvoer.configure(state="disabled")
        self.stop_signaal.clear()
        self.startknop.configure(state="disabled")
        self.stopknop.configure(state="normal")
        self.status.set("Verbinding maken…")
        self.taak = Thread(target=self.luister, args=(poort, seconden), daemon=True)
        self.taak.start()

    def luister(self, poort, seconden):
        try:
            experiment = MorseExperiment(poort)
            try:
                experiment.connect.device.timeout = 500
                eindtijd = monotonic() + seconden
                self.berichten.put(("tijd", eindtijd))
                experiment.lees_morse(
                    toon=lambda teken: self.berichten.put(("teken", teken)),
                    stop=self.stop_signaal,
                    eindtijd=eindtijd,
                )
            finally:
                experiment.connect.close()
            melding = "Gestopt." if self.stop_signaal.is_set() else "Luistertijd voorbij."
        except Exception as fout:
            melding = "Gestopt." if self.stop_signaal.is_set() else f"Arduino-fout: {fout}"
        self.berichten.put(("klaar", melding))

    def stop(self):
        self.stop_signaal.set()
        self.eindtijd = None
        self.stopknop.configure(state="disabled")
        self.status.set("Bezig met stoppen…")

    def sluit(self):
        self.sluiten = True
        self.stop()

    def verwerk_berichten(self):
        if self.sluiten and not self.taak.is_alive():
            self.venster.destroy()
            return

        try:
            while True:
                soort, waarde = self.berichten.get_nowait()
                if soort == "poorten":
                    self.poort["values"] = waarde
                    usb_poort = next((poort for poort in waarde if "usbmodem" in poort), "")
                    self.poort.set(usb_poort)
                    self.startknop.configure(state="normal")
                    self.status.set("Kies de Arduino-poort en klik op Start.")
                elif soort == "teken":
                    self.uitvoer.configure(state="normal")
                    self.uitvoer.insert("end", waarde)
                    self.uitvoer.see("end")
                    self.uitvoer.configure(state="disabled")
                elif soort == "tijd" and not self.stop_signaal.is_set():
                    self.eindtijd = waarde
                elif soort == "klaar":
                    self.eindtijd = None
                    self.startknop.configure(state="normal")
                    self.stopknop.configure(state="disabled")
                    self.status.set(waarde)
                elif soort == "status":
                    self.status.set(waarde)
        except Empty:
            pass

        if self.eindtijd is not None:
            resterend = max(0, math.ceil(self.eindtijd - monotonic()))
            self.status.set(f"Luistert… {resterend} s over")
        self.venster.after(50, self.verwerk_berichten)


def main():
    venster = tk.Tk()
    ReceiverVenster(venster)
    venster.mainloop()


if __name__ == "__main__":
    main()
