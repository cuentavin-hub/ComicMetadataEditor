"""Presentación de la colección como tabla de solo lectura."""

from PySide6.QtCore import QAbstractTableModel, QModelIndex, Qt

from comic_metadata_editor.services.collection import ComicCollection


class ComicTableModel(QAbstractTableModel):
    HEADERS = ("Archivo", "Carpeta", "Número propuesto", "Serie", "Número", "Estado")

    def __init__(self, collection: ComicCollection, parent=None) -> None:
        super().__init__(parent)
        self.collection = collection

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
            item.read_status + (" · Cambios pendientes" if item.pending_changes or item.proposed_number is not None else ""),
        )[index.column()]

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if role == Qt.ItemDataRole.DisplayRole:
            if orientation == Qt.Orientation.Horizontal:
                return self.HEADERS[section]
            return str(section + 1)
        return None
