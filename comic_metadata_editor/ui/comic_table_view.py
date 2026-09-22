"""Tabla que permite añadir CBZ y CBR arrastrados desde el Explorador."""

from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QAbstractItemView, QTableView


class ComicTableView(QTableView):
    paths_dropped = Signal(list)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)
        self.setDragDropMode(QAbstractItemView.DragDropMode.DropOnly)
        self.setDefaultDropAction(Qt.DropAction.CopyAction)
        self.setDropIndicatorShown(False)
        self.setToolTip("Arrastra aquí archivos CBZ o CBR desde el Explorador para añadirlos.")

    @staticmethod
    def comic_paths(mime_data) -> list[Path]:
        paths = []
        for url in mime_data.urls():
            if url.isLocalFile():
                path = Path(url.toLocalFile())
                if path.suffix.lower() in {".cbz", ".cbr"}:
                    paths.append(path)
        return paths

    def _accept_drag(self, event) -> None:
        if (self.isEnabled() and event.possibleActions() & Qt.DropAction.CopyAction
                and self.comic_paths(event.mimeData())):
            event.setDropAction(Qt.DropAction.CopyAction)
            event.accept()
        else:
            event.ignore()

    def dragEnterEvent(self, event) -> None:
        self._accept_drag(event)

    def dragMoveEvent(self, event) -> None:
        self._accept_drag(event)

    def dropEvent(self, event) -> None:
        if not self.isEnabled() or not event.possibleActions() & Qt.DropAction.CopyAction:
            event.ignore()
            return
        paths = self.comic_paths(event.mimeData())
        if not paths:
            event.ignore()
            return
        # Siempre se importan rutas: nunca se solicita mover ni borrar el origen.
        event.setDropAction(Qt.DropAction.CopyAction)
        event.accept()
        self.paths_dropped.emit(paths)
