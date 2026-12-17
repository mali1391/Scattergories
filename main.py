"""Application entry point: create the Qt application and show the main game window."""

import sys
from PySide6.QtWidgets import QApplication
from gui.main_window import MainWindow

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setApplicationName("Esm Famil")
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
