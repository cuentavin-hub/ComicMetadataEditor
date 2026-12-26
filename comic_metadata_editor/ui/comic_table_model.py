"""Presentación de la colección como tabla de solo lectura."""

from comic_metadata_editor.i18n import translate

from PySide6.QtCore import QAbstractTableModel, QModelIndex, Qt

from comic_metadata_editor.services.collection import ComicCollection


class ComicTableModel(QAbstractTableModel):
    HEADERS = ("Archivo", "Carpeta", "Número propuesto", "Serie", "Número", "Estado")

    def __init__(self, collection: ComicCollection, parent=None) -> None:
        super().__init__(parent)
        self.collection = collection
        self.language = "es"

    def set_language(self, language):
        self.language = language
        self.headerDataChanged.emit(Qt.Orientation.Horizontal, 0, len(self.HEADERS) - 1)
        if self.rowCount():
            self.dataChanged.emit(self.index(0, 5), self.index(self.rowCount() - 1, 5))

    def rowCount(self, parent=QModelIndex()) -> int:
        return 0 if parent.isValid() else len(self.collection.items)

    def columnCount(self, parent=QModelIndex()) -> int:
        return 0 if parent.isValid() else len(self.HEADERS)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid() or role != Qt.ItemDataRole.DisplayRole:
            return None
        item = self.collection.items[index.row()]
        return (
            item.path.name,
            str(item.path.parent),
            "" if item.proposed_number is None else str(item.proposed_number),
            item.effective_metadata.get("Series", ""),
            item.metadata.get("Number", ""),
            item.status_message().render(self.language) + (
                " · " + translate(self.language, "Cambios pendientes")
                if item.pending_changes or item.proposed_number is not None else ""
            ),
        )[index.column()]

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if role == Qt.ItemDataRole.DisplayRole:
            if orientation == Qt.Orientation.Horizontal:
                return translate(self.language, self.HEADERS[section])
            return str(section + 1)
        return None
