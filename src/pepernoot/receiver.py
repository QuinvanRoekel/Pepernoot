import pyvisa
import time
rm = pyvisa.ResourceManager("@py")

UNIT = 0.1
THRESHOLD = 10 

def list_resources():
   # Gives the ports for the arduino
    ports = rm.list_resources()
    return ports

# sets variable ports to the port of the arduino
ports= list_resources()

# print(ports)
voltage = 1023

class ArduinoVISADevice_ontvang:
    """ For information to and from the arduino
    Args: port(int): "ASRL(number)::INSTR"
          
    """
    def __init__ (self,port):
      # Opens the arduino
      self.port = port
      self.device = rm.open_resource(f"{self.port}", read_termination="\r\n", write_termination="\n")
    def lees_morse(self):

        self.morse = ""
        light_was_on = False
        started = False
        start = time.time()
        while True:
            value = int(self.device.query("MEAS:CH0?"))
            if value < THRESHOLD:
                light_on = True
            else:
                light_on = False
            duration = (time.time() - start) / UNIT    # tijd in units

            if light_on and not light_was_on:
                # licht gaat AAN: de pauze is voorbij
                if started:
                    if duration >= 10:
                        self.morse = self.morse + " / "
                    elif duration >= 4:
                        self.morse = self.morse + " "
                started = True
                start = time.time()
            elif not light_on and light_was_on:
                # licht gaat UIT: was het een punt of een streep?
                if duration < 1.5:
                    self.morse = self.morse + "."
                else:
                    self.morse = self.morse + "-"
                start = time.time()
            elif not light_on and started and duration > 20:
                # lang niks gezien: bericht is klaar
                break
            light_was_on = light_on
        print(self.morse.strip())
        return self.morse.strip()
            

            