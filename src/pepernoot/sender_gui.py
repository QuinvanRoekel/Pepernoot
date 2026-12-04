import sys
from pepernoot.morse import morse
from pepernoot.sender import list_resources
from PySide6 import QtWidgets
from PySide6.QtCore import Slot

class UserInterface(QtWidgets.QMainWindow):
    def __init__(self):
        """ This method will make the layout of the GUI.
"""
        # initialise the parent class and plot
        super().__init__()

        # create central widget
        # set central widget
        central_widget = QtWidgets.QWidget()
        self.setCentralWidget(central_widget)

        # create vertical layout  
        # set layout of central widget as vertical layout     
        vbox = QtWidgets.QVBoxLayout()     
        central_widget.setLayout(vbox)
                
        # create textbox     
        # add textbox to vertical layout     
        self.textedit = QtWidgets.QTextEdit()  
        vbox.addWidget(self.textedit)

        # create horizontal layout  
        # set layout of central widget as vertical layout     
        hbox = QtWidgets.QHBoxLayout()     
        vbox.addLayout(hbox)

        # create scan widget, connected to the scan_button_clicked function
        scan_button = QtWidgets.QPushButton("Scan")
        hbox.addWidget(scan_button)
        scan_button.clicked.connect(self.scan_button_clicked)

        # create combobox for all the ports. 
        self.ports= QtWidgets.QComboBox()
        self.ports.addItems(list_resources())
        hbox.addWidget(self.ports)
    

    # decorate method with Slot function
    @Slot()
    def scan_button_clicked(self):
        """ This method will activate the plot method if the scan button is clicked.
"""
        send = morse("ASRL9::INSTR")  
        code = send.text_to_morse(self.textedit.toPlainText())
        send.send_morse(code)


def main():
    """ This method will show the GUI and let it respond to every input from the user.
"""
    app = QtWidgets.QApplication(sys.argv)
    ui = UserInterface()
    ui.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()