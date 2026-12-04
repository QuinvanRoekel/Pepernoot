import sys
from time import monotonic, sleep

from .arduino_device import ArduinoVISADevice, list_resources

KANAAL = 1
DREMPEL = 1.5  # Volt
ACTIEF_BOVEN = True  # Zet op False als de spanning daalt bij licht.
PUNTDUUR = 0.200  # Seconden

MORSE = {
    ".-": "A", "-...": "B", "-.-.": "C", "-..": "D", ".": "E",
    "..-.": "F", "--.": "G", "....": "H", "..": "I", ".---": "J",
    "-.-": "K", ".-..": "L", "--": "M", "-.": "N", "---": "O",
    ".--.": "P", "--.-": "Q", ".-.": "R", "...": "S", "-": "T",
    "..-": "U", "...-": "V", ".--": "W", "-..-": "X", "-.--": "Y",
    "--..": "Z",
}


class MorseExperiment:
    """Lees morsetekens uit en toon de letters in de terminal."""

    def __init__(self, name):
        self.connect = ArduinoVISADevice(name)

    def lees_morse(self, toon=None, stop=None, eindtijd=None):
        """Lees tot de stopknop of de eindtijd. Zonder beide blijft dit lopen."""
        if toon is None:
            def toon(teken):
                print(teken, end="", flush=True)

        signaal_aan = False
        laatste_wissel = monotonic()
        tekens = ""
        woord_bezig = False

        while stop is None or not stop.is_set():
            if eindtijd is not None and monotonic() >= eindtijd:
                break
            spanning = self.connect.get_input_voltage(KANAAL)
            boven_drempel = spanning >= DREMPEL
            nieuw_signaal_aan = boven_drempel == ACTIEF_BOVEN

            nu = monotonic()
            if (stop is not None and stop.is_set()) or (
                eindtijd is not None and nu >= eindtijd
            ):
                break
            duur = nu - laatste_wissel

            # Tijdens stilte: druk de letter en eventueel een spatie af.
            if not signaal_aan:
                if tekens and duur >= 2 * PUNTDUUR:
                    toon(MORSE.get(tekens, "?"))
                    tekens = ""
                    woord_bezig = True
                if woord_bezig and duur >= 5 * PUNTDUUR:
                    toon(" ")
                    woord_bezig = False

            # Bij het einde van een puls: voeg een punt of streep toe.
            if signaal_aan and not nieuw_signaal_aan:
                if duur < 2 * PUNTDUUR:
                    tekens += "."
                else:
                    tekens += "-"

            if nieuw_signaal_aan != signaal_aan:
                signaal_aan = nieuw_signaal_aan
                laatste_wissel = nu

            sleep(0.01)


def main():
    if len(sys.argv) == 1:
        print(list_resources())
    else:
        experiment = MorseExperiment(sys.argv[1])
        try:
            experiment.lees_morse()
        except KeyboardInterrupt:
            print()
        finally:
            experiment.connect.close()


if __name__ == "__main__":
    main()
