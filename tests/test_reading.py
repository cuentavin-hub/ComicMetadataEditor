"""Pruebas con CBZ sintéticos; nunca usa una colección real."""

import os
from pathlib import Path
from tempfile import TemporaryDirectory, gettempdir
import unittest
from unittest.mock import patch
from zipfile import ZipFile

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QSettings, Qt
from PySide6.QtWidgets import QApplication

from comic_metadata_editor.formats.cbz import read_cbz
from comic_metadata_editor.services.common_fields import common_fields
from comic_metadata_editor.ui.main_window import MainWindow


class ReadingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.temp = TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        resolved = self.root.resolve()
        temp_root = Path(gettempdir()).resolve()
        assert resolved.is_relative_to(temp_root) and resolved != temp_root
        self.temp.cleanup()

    def cbz(self, name, xml=None, member="ComicInfo.xml"):
        path = self.root / name
        with ZipFile(path, "w") as archive:
            archive.writestr("page.jpg", b"fake image")
            if xml is not None:
                archive.writestr(member, xml)
        return path

    def test_read_and_compare(self):
        first = self.cbz("a.cbz", "<ComicInfo><Series>Serie</Series><Number>1</Number>"
                         "<Writer>Ana</Writer><Pages><Page Image='0'/></Pages></ComicInfo>")
        second = self.cbz("b.cbz", "<ComicInfo><Series>Serie</Series><Number>2</Number>"
                          "</ComicInfo>", "metadata/comicinfo.XML")
        before = {path: path.read_bytes() for path in (first, second)}
        items = [read_cbz(first), read_cbz(second)]
        fields = {field.name: field for field in common_fields(items)}
        self.assertEqual(fields["Series"].value, "Serie")
        self.assertEqual(fields["Series"].state, "Común")
        self.assertEqual(fields["Number"].state, "Valores distintos o ausentes")
        self.assertEqual(fields["Writer"].state, "Valores distintos o ausentes")
        self.assertEqual(fields["Title"].state, "Sin valor")
        self.assertNotIn("Pages", fields)
        for path, contents in before.items():
            self.assertEqual(path.read_bytes(), contents)

    def test_missing_invalid_and_ambiguous(self):
        missing = read_cbz(self.cbz("missing.cbz"))
        self.assertEqual(missing.read_status, "Sin ComicInfo.xml")
        for name, content in (("broken.cbz", "<ComicInfo>"),
                              ("root.cbz", "<Other/>")):
            self.assertTrue(read_cbz(self.cbz(name, content)).read_status.startswith("Error:"))
        corrupt = self.root / "corrupt.cbz"
        corrupt.write_bytes(b"not zip")
        error_item = read_cbz(corrupt)
        self.assertTrue(error_item.read_status.startswith("Error:"))
        self.assertEqual(common_fields([missing, error_item])[0].state,
                         "No verificable: error de lectura")
        ambiguous = self.cbz("ambiguous.cbz", "<ComicInfo/>", "a/ComicInfo.xml")
        with ZipFile(ambiguous, "a") as archive:
            archive.writestr("b/ComicInfo.xml", "<ComicInfo/>")
        self.assertTrue(read_cbz(ambiguous).read_status.startswith("Error:"))

    def test_ui_selection_numbering_and_removal(self):
        paths = [self.cbz(f"{n}.cbz", f"<ComicInfo><Series>Serie</Series>"
                          f"<Number>{n}</Number></ComicInfo>") for n in (1, 2)]
        original = {path: path.read_bytes() for path in paths}
        window = MainWindow(QSettings(str(self.root / "ui.ini"), QSettings.Format.IniFormat))
        self.assertEqual(window.table_model.rowCount(), 0)
        self.assertEqual(window.splitter.orientation(), Qt.Orientation.Horizontal)
        window._add_paths([*paths, paths[0]])
        self.assertEqual(window.table_model.rowCount(), 2)
        window.table.selectRow(0)
        self.assertIn("al archivo seleccionado", window.common_scope.text())
        number_row = next(row for row in range(window.common_table.rowCount())
                          if window.common_table.item(row, 0).text() == "Number")
        self.assertEqual(window.common_table.item(number_row, 1).text(), "1")
        window.start_number.setValue(10)
        window.number_button.click()
        self.assertEqual([item.proposed_number for item in window.collection.items], [10, 11])
        self.assertEqual(window.collection.items[0].metadata["Number"], "1")
        window.remove_button.click()
        self.assertEqual(window.table_model.rowCount(), 1)
        window.clear_button.click()
        self.assertEqual(window.common_table.rowCount(), 0)
        window.show()
        self.app.processEvents()
        window.close()
        for path, contents in original.items():
            self.assertEqual(path.read_bytes(), contents)

    def test_edits_follow_selection_and_preserve_untouched_fields(self):
        paths = [self.cbz(f"{n}.cbz", f"<ComicInfo><Series>Serie</Series>"
                         f"<Number>{n}</Number></ComicInfo>") for n in (1, 2)]
        window = MainWindow(QSettings(str(self.root / "ui.ini"), QSettings.Format.IniFormat))
        window._add_paths(paths)
        window.table.selectRow(0)
        series_row = next(row for row in range(window.common_table.rowCount())
                          if window.common_table.item(row, 0).text() == "Series")
        window.common_table.item(series_row, 1).setText("Editada")
        self.assertEqual(window.collection.items[0].pending_changes, {"Series": "Editada"})
        self.assertEqual(window.collection.items[1].pending_changes, {})
        self.assertEqual(window.collection.items[0].metadata["Series"], "Serie")
        window.table.clearSelection()
        window.set_field("Writer", "Ana")
        self.assertTrue(all(item.pending_changes["Writer"] == "Ana" for item in window.collection.items))
        window.number()
        window.set_field("Number", "7")
        self.assertTrue(all(item.proposed_number is None for item in window.collection.items))
        window.discard_changes()
        self.assertTrue(all(not item.pending_changes for item in window.collection.items))
        window.close()

    def test_export_button_runs_worker_and_restores_interface(self):
        path = self.cbz("export.cbz", "<ComicInfo><Series>Original</Series></ComicInfo>")
        original = path.read_bytes()
        settings = QSettings(str(self.root / "settings.ini"), QSettings.Format.IniFormat)
        window = MainWindow(settings=settings)
        window.output_directory.setText(str(self.root))
        window._add_paths([path])
        window.set_field("Series", "Copia")
        module = "comic_metadata_editor.ui.main_window"
        with patch(f"{module}.QFileDialog.getExistingDirectory") as chooser, \
             patch(f"{module}.QMessageBox.information") as success, \
             patch(f"{module}.QMessageBox.warning") as failure:
            window.export_button.click()
            self.assertFalse(window.centralWidget().isEnabled())
            self.assertTrue(window.export_worker.wait(10000))
            self.app.processEvents()
            self.assertTrue(window.centralWidget().isEnabled())
            self.assertIsNone(window.export_worker)
            success.assert_called_once()
            failure.assert_not_called()
            chooser.assert_not_called()
        copy_path = self.root / self.root.name / path.name
        from comic_metadata_editor.formats.cbz import read_cbz
        self.assertEqual(read_cbz(copy_path).metadata["Series"], "Copia")
        self.assertEqual(path.read_bytes(), original)
        window.close()
        restored = MainWindow(settings=QSettings(str(self.root / "settings.ini"), QSettings.Format.IniFormat))
        self.assertEqual(restored.output_directory.text(), str(self.root))
        restored.close()


if __name__ == "__main__":
    unittest.main()
