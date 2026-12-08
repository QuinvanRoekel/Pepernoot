import pyvisa
import time

rm = pyvisa.ResourceManager("@py")


def list_resources():
   # Gives the ports for the arduino
    ports = rm.list_resources()
    return ports

# sets variable ports to the port of the arduino
ports= list_resources()

print(ports)
port= "ASRL9::INSTR"
voltage = 1023

class ArduinoVISADevice_send:
    """ For information to and from the arduino
    Args: port(int): "ASRL(number)::INSTR"
          Sleep(int): Time of wait before next round in for-loop
    """
    def __init__ (self,port):
      # Opens the arduino
      self.port = port
      self.device = rm.open_resource(f"{self.port}", read_termination="\r\n", write_termination="\n")
    
    def lights_on(self):
        self.device.query("OUT:CH0 1023")
    
    def lights_off(self):
        self.device.query("OUT:CH0 0")
    def sleep(self,sleep):
        time.sleep(sleep)

