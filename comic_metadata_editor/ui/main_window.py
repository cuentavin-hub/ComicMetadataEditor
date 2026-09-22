"""Edición en memoria y exportación a copias independientes."""

from copy import deepcopy
from pathlib import Path

from PySide6.QtCore import QItemSelection, QItemSelectionModel, QSettings, Qt
from PySide6.QtWidgets import (
    QAbstractItemView, QCheckBox, QFileDialog, QFormLayout, QGroupBox,
    QHBoxLayout, QHeaderView, QLabel, QLineEdit, QMainWindow, QMessageBox,
    QPushButton, QSpinBox, QSplitter, QTableWidget,
    QTableWidgetItem, QVBoxLayout, QWidget,
)

from comic_metadata_editor.services.collection import ComicCollection
from comic_metadata_editor.services.common_fields import common_fields
from comic_metadata_editor.ui.comic_table_model import ComicTableModel
from comic_metadata_editor.ui.comic_table_view import ComicTableView
from comic_metadata_editor.ui.export_worker import ExportWorker


class MainWindow(QMainWindow):
    def __init__(self, settings=None) -> None:
        super().__init__()
        self.setWindowTitle("Comic Metadata Editor")
        self.resize(1400, 800)
        self.collection = ComicCollection()
        self.table_model = ComicTableModel(self.collection, self)
        self.export_worker = None
        self.settings = settings if settings is not None else QSettings("ComicMetadataEditor", "ComicMetadataEditor")

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        self.splitter.setChildrenCollapsible(False)
        left = QWidget()
        panels = QVBoxLayout(left)
        panels.setContentsMargins(0, 0, 0, 0)
        right = QWidget()
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(0, 0, 0, 0)
        toolbar = QHBoxLayout()
        self.add_files_button = QPushButton("Añadir archivos")
        self.add_folder_button = QPushButton("Añadir carpeta")
        self.remove_button = QPushButton("Eliminar")
        self.clear_button = QPushButton("Vaciar")
        for button in (
            self.add_files_button, self.add_folder_button,
            self.remove_button, self.clear_button,
        ):
            toolbar.addWidget(button)
        toolbar.addStretch()
        right_layout.addLayout(toolbar)
        column_controls = QHBoxLayout()
        self.auto_columns = QCheckBox("Ajuste automático de columnas")
        self.auto_columns.setToolTip("Ajusta los anchos al contenido. Desmarca para arrastrar los bordes manualmente.")
        self.fit_columns_button = QPushButton("Ajustar al contenido")
        self.fit_columns_button.setToolTip("Ajusta todas las columnas una vez, conservando el modo manual.")
        column_controls.addWidget(self.auto_columns)
        column_controls.addWidget(self.fit_columns_button)
        column_controls.addStretch()
        right_layout.addLayout(column_controls)
        order_controls = QHBoxLayout()
        self.move_up_button = QPushButton("↑ Subir")
        self.move_down_button = QPushButton("↓ Bajar")
        self.move_up_button.setToolTip("Mueve los archivos seleccionados una posición hacia arriba.")
        self.move_down_button.setToolTip("Mueve los archivos seleccionados una posición hacia abajo.")
        order_controls.addWidget(self.move_up_button)
        order_controls.addWidget(self.move_down_button)
        order_controls.addStretch()
        right_layout.addLayout(order_controls)

        self.table = ComicTableView()
        self.table.paths_dropped.connect(self._add_paths)
        self.table.setModel(self.table_model)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.table.horizontalHeader().setMinimumSectionSize(50)
        self.table.horizontalHeader().setToolTip(
            "En modo manual, arrastra el borde de una columna o haz doble clic para ajustarla al contenido."
        )
        self.table.setColumnWidth(0, 280)
        self.table.setColumnWidth(2, 150)
        self.table.setColumnWidth(3, 140)
        self.table.setColumnWidth(4, 70)
        self.table.setColumnWidth(5, 190)
        right_layout.addWidget(self.table, 1)
        right_layout.addWidget(QLabel("Arrastra y suelta archivos CBZ o CBR sobre la lista para añadirlos."))
        self.auto_columns.toggled.connect(self.set_auto_columns)
        self.fit_columns_button.clicked.connect(self.table.resizeColumnsToContents)
        self.auto_columns.setChecked(True)

        common = QGroupBox("Campos comunes")
        common_layout = QVBoxLayout(common)
        self.common_scope = QLabel()
        self.common_scope.setWordWrap(True)
        common_layout.addWidget(self.common_scope)
        self.common_table = QTableWidget(0, 3)
        self.common_table.setHorizontalHeaderLabels(["Campo", "Valor", "Estado"])
        self.common_table.setEditTriggers(
            QAbstractItemView.EditTrigger.DoubleClicked | QAbstractItemView.EditTrigger.EditKeyPressed
        )
        self.common_table.setAlternatingRowColors(True)
        self.common_table.verticalHeader().hide()
        self.common_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.common_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.common_table.setColumnWidth(0, 100)
        self.common_table.setColumnWidth(2, 140)
        common_layout.addWidget(self.common_table)
        edit_hint = QLabel("Doble clic en Valor para editar. Solo se aplican los campos que cambies.")
        edit_hint.setWordWrap(True)
        common_layout.addWidget(edit_hint)
        self.clear_field_button = QPushButton("Vaciar campo seleccionado")
        common_layout.addWidget(self.clear_field_button)
        panels.addWidget(common, 1)

        numbering = QGroupBox("Numeración")
        numbering_layout = QFormLayout(numbering)
        self.start_number = QSpinBox()
        self.start_number.setRange(0, 1_000_000)
        self.start_number.setValue(1)
        self.increment = QSpinBox()
        self.increment.setRange(1, 1_000_000)
        self.increment.setValue(1)
        self.number_button = QPushButton("Numerar")
        numbering_layout.addRow("Número inicial", self.start_number)
        numbering_layout.addRow("Incremento", self.increment)
        numbering_layout.addRow(self.number_button)
        hint = QLabel("Aplica a toda la lista, en orden. Se guardará en las copias.")
        hint.setWordWrap(True)
        numbering_layout.addRow(hint)
        panels.addWidget(numbering)
        output_group = QGroupBox("Ubicación de salida")
        output_layout = QVBoxLayout(output_group)
        output_row = QHBoxLayout()
        self.output_directory = QLineEdit(str(self.settings.value("export/output_directory", "")))
        self.output_directory.setPlaceholderText("Elige una carpeta de salida…")
        self.browse_output_button = QPushButton("Examinar…")
        output_row.addWidget(self.output_directory, 1)
        output_row.addWidget(self.browse_output_button)
        output_layout.addLayout(output_row)
        output_hint = QLabel("Se recuerda entre sesiones. Se crea una carpeta por origen; si existe, se añade (2), (3)…")
        output_hint.setWordWrap(True)
        output_layout.addWidget(output_hint)
        panels.addWidget(output_group)
        self.discard_button = QPushButton("Descartar todos los cambios")
        self.export_button = QPushButton("Exportar copias de toda la lista")
        panels.addWidget(self.discard_button)
        panels.addWidget(self.export_button)
        self.splitter.addWidget(left)
        self.splitter.addWidget(right)
        self.splitter.setSizes([460, 920])
        self.splitter.setStretchFactor(0, 1)
        self.splitter.setStretchFactor(1, 2)
        layout.addWidget(self.splitter, 1)
        layout.addWidget(QLabel("Los originales se conservan. Los cambios se guardan únicamente en una carpeta nueva."))

        self.add_files_button.clicked.connect(self.add_files)
        self.add_folder_button.clicked.connect(self.add_folder)
        self.remove_button.clicked.connect(self.remove_selected)
        self.clear_button.clicked.connect(self.clear)
        self.move_up_button.clicked.connect(lambda: self.move_selected(-1))
        self.move_down_button.clicked.connect(lambda: self.move_selected(1))
        self.number_button.clicked.connect(self.number)
        self.common_table.itemChanged.connect(self.edit_common_field)
        self.clear_field_button.clicked.connect(self.clear_selected_field)
        self.discard_button.clicked.connect(self.discard_changes)
        self.export_button.clicked.connect(self.export_copies)
        self.browse_output_button.clicked.connect(self.choose_output_directory)
        self.output_directory.editingFinished.connect(self.save_output_directory)
        self.output_directory.textChanged.connect(
            lambda text: self.export_button.setEnabled(bool(text.strip()) and bool(self.collection.items))
        )
        self.table.selectionModel().selectionChanged.connect(self.update_controls)
        self.update_controls()

    def set_auto_columns(self, enabled: bool) -> None:
        mode = (QHeaderView.ResizeMode.ResizeToContents if enabled
                else QHeaderView.ResizeMode.Interactive)
        self.table.horizontalHeader().setSectionResizeMode(mode)
        self.fit_columns_button.setEnabled(not enabled)

    def update_controls(self, *_args) -> None:
        has_items = bool(self.collection.items)
        self.clear_button.setEnabled(has_items)
        self.number_button.setEnabled(has_items)
        self.export_button.setEnabled(has_items and bool(self.output_directory.text().strip()))
        self.discard_button.setEnabled(has_items)
        self.clear_field_button.setEnabled(has_items)
        self.remove_button.setEnabled(bool(self.table.selectionModel().selectedRows()))
        rows = sorted(index.row() for index in self.table.selectionModel().selectedRows())
        self.move_up_button.setEnabled(bool(rows) and rows[0] > 0)
        self.move_down_button.setEnabled(bool(rows) and rows[-1] < len(self.collection.items) - 1)
        self.statusBar().showMessage(f"{len(self.collection.items)} archivos en la lista")
        self.update_common_fields()

    def update_common_fields(self) -> None:
        rows = sorted(index.row() for index in self.table.selectionModel().selectedRows())
        items = [self.collection.items[row] for row in rows] if rows else self.collection.items
        scope = "seleccionados" if rows else "de la lista"
        self.common_scope.setText(
            f"Los cambios se aplican a {len(items)} archivos {scope}."
            if items else "Añade archivos CBZ o CBR para consultar sus metadatos."
        )
        fields = common_fields(items)
        self.common_table.blockSignals(True)
        self.common_table.setRowCount(len(fields))
        for row, field in enumerate(fields):
            pending = any(field.name in item.pending_changes or
                          (field.name == "Number" and item.proposed_number is not None)
                          for item in items)
            state = f"Pendiente · {field.state}" if pending else field.state
            for column, value in enumerate((field.name, field.value, state)):
                cell = QTableWidgetItem(value)
                cell.setToolTip(value)
                if column != 1:
                    cell.setFlags(cell.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.common_table.setItem(row, column, cell)
        self.common_table.blockSignals(False)

    def scoped_items(self):
        rows = sorted(index.row() for index in self.table.selectionModel().selectedRows())
        return [self.collection.items[row] for row in rows] if rows else self.collection.items

    def set_field(self, name: str, value: str) -> None:
        for item in self.scoped_items():
            item.pending_changes[name] = value
            if name == "Number":
                item.proposed_number = None
        if self.collection.items:
            self.table_model.dataChanged.emit(
                self.table_model.index(0, 0),
                self.table_model.index(len(self.collection.items) - 1, 5),
            )

    def edit_common_field(self, cell) -> None:
        if cell.column() != 1:
            return
        name = self.common_table.item(cell.row(), 0).text()
        self.set_field(name, cell.text())
        self.common_table.blockSignals(True)
        self.common_table.item(cell.row(), 2).setText("Pendiente · Común")
        self.common_table.blockSignals(False)

    def clear_selected_field(self) -> None:
        row = self.common_table.currentRow()
        if row < 0:
            return
        self.set_field(self.common_table.item(row, 0).text(), "")
        self.update_common_fields()

    def discard_changes(self) -> None:
        for item in self.collection.items:
            item.pending_changes.clear()
            item.proposed_number = None
        if self.collection.items:
            self.table_model.dataChanged.emit(
                self.table_model.index(0, 0),
                self.table_model.index(len(self.collection.items) - 1, 5),
            )
        self.update_common_fields()

    def choose_output_directory(self) -> None:
        destination = QFileDialog.getExistingDirectory(
            self, "Ubicación de salida", self.output_directory.text().strip()
        )
        if destination:
            self.output_directory.setText(destination)
            self.save_output_directory()

    def save_output_directory(self) -> None:
        self.settings.setValue("export/output_directory", self.output_directory.text().strip())
        self.settings.sync()
        if self.settings.status() != QSettings.Status.NoError:
            self.statusBar().showMessage("No se ha podido recordar la ubicación de salida para la próxima sesión.")

    def export_copies(self) -> None:
        destination = Path(self.output_directory.text().strip()).expanduser()
        if not self.output_directory.text().strip() or not destination.is_absolute() or not destination.is_dir():
            QMessageBox.warning(self, "Ubicación de salida", "Indica una carpeta de salida existente con su ruta completa.")
            return
        self.save_output_directory()
        self.export_worker = ExportWorker(deepcopy(self.collection.items), Path(destination), self)
        self.export_worker.progress.connect(
            lambda done, total: self.statusBar().showMessage(f"Exportando copias: {done}/{total}")
        )
        self.export_worker.finished.connect(self.export_finished)
        self.centralWidget().setEnabled(False)
        self.statusBar().showMessage("Exportando copias… Los originales se conservan.")
        self.export_worker.start()

    def export_finished(self) -> None:
        worker = self.export_worker
        self.centralWidget().setEnabled(True)
        self.update_controls()
        if worker.error:
            QMessageBox.warning(self, "No se completó la exportación", worker.error)
        else:
            QMessageBox.information(self, "Copias creadas",
                f"Se han exportado {len(worker.items)} cómics en:\n{worker.output}\n\n"
                "Los originales permanecen intactos.")
        self.export_worker = None
        worker.deleteLater()

    def closeEvent(self, event) -> None:
        if self.export_worker is not None and self.export_worker.isRunning():
            self.statusBar().showMessage("Espera a que termine la exportación para cerrar la aplicación.")
            event.ignore()
        else:
            super().closeEvent(event)

    def _change_collection(self, operation) -> None:
        self.table_model.beginResetModel()
        try:
            operation()
        finally:
            self.table_model.endResetModel()
            self.update_controls()

    def _add_paths(self, paths) -> None:
        try:
            self._change_collection(lambda: self.collection.add_paths(paths))
        except OSError as error:
            QMessageBox.warning(self, "No se pudieron añadir los archivos", str(error))

    def add_files(self) -> None:
        paths, _ = QFileDialog.getOpenFileNames(
            self, "Añadir archivos", "", "Cómics (*.cbz *.cbr);;CBZ (*.cbz);;CBR (*.cbr)"
        )
        self._add_paths(Path(path) for path in paths)

    def add_folder(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, "Añadir carpeta")
        if not folder:
            return
        try:
            paths = sorted(Path(folder).iterdir(), key=lambda path: path.name.casefold())
        except OSError as error:
            QMessageBox.warning(self, "No se pudo abrir la carpeta", str(error))
            return
        self._add_paths(paths)

    def remove_selected(self) -> None:
        rows = [index.row() for index in self.table.selectionModel().selectedRows()]
        self._change_collection(lambda: self.collection.remove_rows(rows))

    def move_selected(self, direction: int) -> None:
        rows = [index.row() for index in self.table.selectionModel().selectedRows()]
        if not rows:
            return
        self.table_model.beginResetModel()
        try:
            moved = self.collection.move_rows(rows, direction)
        finally:
            self.table_model.endResetModel()
        selection = QItemSelection()
        for row in moved:
            selection.select(self.table_model.index(row, 0),
                             self.table_model.index(row, self.table_model.columnCount() - 1))
        model = self.table.selectionModel()
        model.select(selection, QItemSelectionModel.SelectionFlag.ClearAndSelect)
        current = self.table_model.index(moved[0], 0)
        model.setCurrentIndex(current, QItemSelectionModel.SelectionFlag.NoUpdate)
        self.table.scrollTo(current)
        self.update_controls()

    def clear(self) -> None:
        self._change_collection(self.collection.clear)

    def number(self) -> None:
        self.collection.number(self.start_number.value(), self.increment.value())
        if self.collection.items:
            self.table_model.dataChanged.emit(
                self.table_model.index(0, 2),
                self.table_model.index(len(self.collection.items) - 1, 2),
            )
        self.update_common_fields()
