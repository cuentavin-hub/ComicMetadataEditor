"""Exportación en segundo plano para mantener la ventana disponible."""

from pathlib import Path

from PySide6.QtCore import QThread, Signal

from comic_metadata_editor.services.export import export_copies


class ExportWorker(QThread):
    progress = Signal(int, int)

    def __init__(self, items, destination: Path, parent=None):
        super().__init__(parent)
        self.items = items
        self.destination = destination
        self.output: Path | None = None
        self.error = ""

    def run(self):
        try:
            self.output = export_copies(self.items, self.destination, self.progress.emit)
        except Exception as error:
            self.error = str(error)
