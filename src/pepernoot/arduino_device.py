import pyvisa


def list_resources():
    """Geef de beschikbare VISA-poorten terug."""
    manager = pyvisa.ResourceManager("@py")
    try:
        return manager.list_resources()
    finally:
        manager.close()


class ArduinoVISADevice:
    """Lees een Arduino uit via VISA, zoals in de diodeproef."""

    def __init__(self, name):
        self.manager = pyvisa.ResourceManager("@py")
        try:
            self.device = self.manager.open_resource(
                name, read_termination="\r\n", write_termination="\n"
            )
        except Exception:
            self.manager.close()
            raise

    def get_input_voltage(self, channel):
        """Lees de spanning op een meetkanaal in volt."""
        meetwaarde = float(self.device.query(f"MEAS:CH{channel}?"))
        return meetwaarde * 3.3 / 1023

    def close(self):
        try:
            self.device.close()
        finally:
            self.manager.close()
