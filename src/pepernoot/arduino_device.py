import pyvisa

rm = pyvisa.ResourceManager("@py")


def list_resources():
    """Geef de beschikbare VISA-poorten terug."""
    ports = rm.list_resources()
    return ports


class ArduinoVISADevice:
    """Lees een Arduino uit via VISA, zoals in de diodeproef."""

    def __init__(self, name):
        self.device = rm.open_resource(
            name,
            read_termination="\r\n",
            write_termination="\n",
        )

    def get_input_voltage(self, channel):
        """Lees de spanning op een meetkanaal in volt."""
        opdracht = f"MEAS:CH{channel}?"
        antwoord = self.device.query(opdracht)
        meetwaarde = float(antwoord)
        volledige_spanning = 3.3
        maximale_meetwaarde = 1023
        spanning = meetwaarde / maximale_meetwaarde * volledige_spanning
        return spanning

    def close(self):
        self.device.close()
