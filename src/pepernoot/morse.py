from pepernoot.sender import ArduinoVISADevice_send
from pepernoot.receiver import ArduinoVISADevice_ontvang

morse_code = {
    # Letters
    "A": ".-",    "B": "-...",  "C": "-.-.",  "D": "-..",
    "E": ".",     "F": "..-.",  "G": "--.",   "H": "....",
    "I": "..",    "J": ".---",  "K": "-.-",   "L": ".-..",
    "M": "--",    "N": "-.",    "O": "---",   "P": ".--.",
    "Q": "--.-",  "R": ".-.",   "S": "...",   "T": "-",
    "U": "..-",   "V": "...-",  "W": ".--",   "X": "-..-",
    "Y": "-.--",  "Z": "--..",

    # Cijfers
    "0": "-----", "1": ".----", "2": "..---", "3": "...--",
    "4": "....-", "5": ".....", "6": "-....", "7": "--...",
    "8": "---..", "9": "----.",

    # Leestekens
    ".": ".-.-.-",   # punt
    ",": "--..--",   # komma
    "?": "..--..",   # vraagteken
    "'": ".----.",   # apostrof
    "!": "-.-.--",   # uitroepteken
    "/": "-..-.",    # schuine streep
    "(": "-.--.",    # haakje openen
    ")": "-.--.-",   # haakje sluiten
    "&": ".-...",    # ampersand
    ":": "---...",   # dubbele punt
    ";": "-.-.-.",   # puntkomma
    "=": "-...-",    # is-gelijkteken
    "+": ".-.-.",    # plusteken
    "-": "-....-",   # koppelteken / min
    "_": "..--.-",   # underscore
    '"': ".-..-.",   # aanhalingsteken
    "$": "...-..-",  # dollarteken
    "@": ".--.-.",   # apenstaartje
}
port= "ASRL9::INSTR"

UNIT = 0.1


class morse:
    
    def __init__(self,port=None):
        if port is not None:
            self.diode = ArduinoVISADevice_send(port)


    def text_to_morse(self,text):

        self.morse = ""
        for letter in text.upper():
            if letter == " ":
                self.morse = self.morse + "/"
            elif letter in morse_code:
                self.morse = self.morse + morse_code[letter] + " "
        print(self.morse.strip())
        return self.morse.strip()

    def morse_to_text(self,morse):
        self.text = ""
        code = ""
        for sign in morse + " ":
            if sign == "." or sign == "-":
                code = code + sign
            elif sign == " " or sign == "/":
                for letter in morse_code:
                    if morse_code[letter] == code:
                        self.text = self.text + letter
                code = ""
                if sign == "/":
                    self.text = self.text + " "
        print(self.text.strip())
        return self.text.strip()
 
    def send_morse(self,morse):
        self.morse = morse
        # Sends the morse code to the Arduino as light
        for sign in self.morse:
            if sign == ".":
                self.diode.lights_on()
                self.diode.sleep(UNIT)  
                self.diode.lights_off()
                self.diode.sleep(UNIT)
            elif sign == "-":
                self.diode.lights_on()
                self.diode.sleep(2*UNIT)
                self.diode.lights_off()
                self.diode.sleep(UNIT)
            elif sign == " ":
                self.diode.sleep(6 * UNIT)      
            elif sign == "/":
                self.diode.sleep(14 * UNIT) 
        self.diode.lights_off()

# send = morse("ASRL9::INSTR")  


# woord= send.morse_to_text(morser)