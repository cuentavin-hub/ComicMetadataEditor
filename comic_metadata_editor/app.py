"""Creación de la aplicación Qt y su ventana principal."""

import sys

from PySide6.QtWidgets import QApplication

from comic_metadata_editor.ui.main_window import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("Comic Metadata Editor")
    app.setStyle("Fusion")
    window = MainWindow()
    window.show()
    return app.exec()
