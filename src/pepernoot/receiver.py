import sys
from contextlib import closing, suppress
from threading import Event
from time import monotonic, sleep

from .arduino_device import ArduinoVISADevice, list_resources

KANAAL = 1
DREMPEL = 0.1  # Volt
ACTIEF_BOVEN = True  # Zet op False als de spanning daalt bij licht.
PUNTDUUR = 0.200  # Seconden

MORSE = {
    ".-": "A",
    "-...": "B",
    "-.-.": "C",
    "-..": "D",
    ".": "E",
    "..-.": "F",
    "--.": "G",
    "....": "H",
    "..": "I",
    ".---": "J",
    "-.-": "K",
    ".-..": "L",
    "--": "M",
    "-.": "N",
    "---": "O",
    ".--.": "P",
    "--.-": "Q",
    ".-.": "R",
    "...": "S",
    "-": "T",
    "..-": "U",
    "...-": "V",
    ".--": "W",
    "-..-": "X",
    "-.--": "Y",
    "--..": "Z",
}


class MorseExperiment:
    """Lees morsetekens uit en toon de letters in de terminal."""

    def __init__(self, name):
        self.connect = ArduinoVISADevice(name)

    def lees_morse(self, toon=None, stop=None, eindtijd=None):
        """Vertaal lichtpulsen naar letters en spaties."""
        if toon is None:
            def toon(teken):
                print(teken, end="", flush=True)

        if stop is None:
            stop = Event()

        grens_streep = 2 * PUNTDUUR
        letterpauze = 2 * PUNTDUUR
        woordpauze = 5 * PUNTDUUR

        licht_was_aan = False
        laatste_wissel = monotonic()
        morse_letter = ""
        spatie_nodig = False

        while True:
            if stop.is_set():
                break
            if eindtijd is not None:
                if monotonic() >= eindtijd:
                    break

            spanning = self.connect.get_input_voltage(KANAAL)
            nu = monotonic()
            if stop.is_set():
                break
            if eindtijd is not None:
                if nu >= eindtijd:
                    break

            licht_is_aan = spanning >= DREMPEL
            if not ACTIEF_BOVEN:
                licht_is_aan = not licht_is_aan
            duur = nu - laatste_wissel

            if licht_was_aan:
                # Licht gaat uit: de puls is compleet.
                if not licht_is_aan:
                    if duur < grens_streep:
                        morse_letter += "."
                    else:
                        morse_letter += "-"
            else:
                # Licht was uit: kijk of de pauze lang genoeg is.
                letter_klaar = duur >= letterpauze
                if letter_klaar and morse_letter:
                    letter = MORSE.get(morse_letter, "?")
                    toon(letter)
                    morse_letter = ""
                    spatie_nodig = True
                woord_klaar = duur >= woordpauze
                if woord_klaar and spatie_nodig:
                    toon(" ")
                    spatie_nodig = False

            if licht_is_aan != licht_was_aan:
                laatste_wissel = nu
                licht_was_aan = licht_is_aan

            sleep(0.01)


def toon_spanning(arduino):
    """Toon elke halve seconde de laagste en hoogste sensorspanning."""
    while True:
        waarden = []
        eindtijd = monotonic() + 0.5
        while monotonic() < eindtijd:
            spanning = arduino.get_input_voltage(KANAAL)
            waarden.append(spanning)
            sleep(0.01)

        if waarden:
            laag = min(waarden)
            hoog = max(waarden)
            print(f"Kanaal {KANAAL}: {laag:.3f}–{hoog:.3f} V", flush=True)


def main():
    if len(sys.argv) == 1:
        poorten = list_resources()
        print(poorten)
        return

    poort = sys.argv[1]
    experiment = MorseExperiment(poort)
    with closing(experiment.connect):
        with suppress(KeyboardInterrupt):
            if "--meet" in sys.argv[2:]:
                toon_spanning(experiment.connect)
            else:
                experiment.lees_morse()
    print()


if __name__ == "__main__":
    main()
