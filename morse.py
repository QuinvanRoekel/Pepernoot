"""
Morsecode-zender met time.sleep

Typ een tekst en het programma "speelt" de morsecode af:
een punt (.) en een streep (-) verschijnen met de juiste timing,
en je hoort een piepje als je terminal dat ondersteunt.

Standaard morse-timing (in "eenheden"):
  punt              = 1 eenheid
  streep            = 3 eenheden
  pauze binnen letter = 1 eenheid
  pauze tussen letters = 3 eenheden
  pauze tussen woorden = 7 eenheden
"""

import time
import sys
from pepernoot.controller import ArduinoVISADevice, list_resources
# Lengte van 1 eenheid in seconden (kleiner = sneller)
EENHEID = 0.2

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
diode.lights_out(0.01)
zin_gebruik="Dit is een test"

class Morse:
    def text_to_morse(text):
        # Turns "SOS" into "... --- ..."
        # Letters are separated by a space, words by " / "
        morse = ""
        for letter in text.upper():
            if letter == " ":
                morse = morse + "/ "
            elif letter in morse_code:
                morse = morse + morse_code[letter] + " "
        return morse.strip()


    def morse_to_text(morse):
        # Turns "... --- ..." into "SOS"
        text = ""
        for code in morse.split(" "):
            if code == "/":
                text = text + " "
            for letter in morse_code:
                if morse_code[letter] == code:
                    text = text + letter
        return text


    def light(on_time):
        # Light on at full voltage, wait, then light off
        diode.device.query("OUT:CH0 1023")
        time.sleep(on_time)
        diode.device.query("OUT:CH0 0")


    def send_morse(morse):
        # Sends the morse code to the Arduino as light
        for sign in morse:
            if sign == ".":
                light(unit)
                time.sleep(unit)          # short pause after a dot
            elif sign == "-":
                light(3 * unit)
                time.sleep(unit)          # short pause after a dash
            elif sign == " ":
                time.sleep(2 * unit)      # pause between letters (3 units in total)
            elif sign == "/":
                time.sleep(4 * unit)      # pause between words (7 units in total)


    while True:
        text = input("Type text or morse code ('stop' to quit): ")
        if text == "stop":
            break

        # If the input only has dots, dashes, slashes and spaces it is morse code
        if set(text) <= set(".-/ "):
            morse = text
            print("Text:", morse_to_text(morse))
        else:
            morse = text_to_morse(text)
            print("Morse:", morse)

        send_morse(morse)

    diode.device.query("OUT:CH0 0")