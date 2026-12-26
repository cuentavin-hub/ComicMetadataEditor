"""Language switching must never translate stored values or reset a batch."""
import os
from pathlib import Path
from string import Formatter
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QSettings, Qt
from PySide6.QtWidgets import QApplication, QMessageBox

from comic_metadata_editor.formats.cbz import read_cbz
from comic_metadata_editor.i18n import EN
from comic_metadata_editor.ui.main_window import MainWindow


class LanguageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.w = self.open_editor()

    def open_editor(self):
        settings = QSettings(str(self.root / "settings.ini"), QSettings.Format.IniFormat)
        w = MainWindow(settings=settings)
        self.addCleanup(w.close)
        return w

    def comic(self, name, xml="<ComicInfo><Series>Serie</Series></ComicInfo>"):
        path = self.root / (name + ".cbz")
        with ZipFile(path, "w") as archive:
            if xml:
                archive.writestr("ComicInfo.xml", xml)
            archive.writestr("1.jpg", b"page")
        return path

    def switch(self, language):
        self.w.language_combo.setCurrentIndex(self.w.language_combo.findData(language))
        self.app.processEvents()

    def test_persistence_and_independent_windows(self):
        self.assertEqual(self.w.language, "es")
        self.switch("en")
        self.assertEqual(self.w.add_folder_button.text(), "Add folder")
        self.assertEqual(self.w.table_model.headerData(0, Qt.Orientation.Horizontal), "File")
        other = self.open_editor()
        self.assertEqual(other.language, "en")
        self.switch("es")
        self.assertEqual(other.language, "en")
        self.assertEqual(self.open_editor().language, "es")

    def test_switch_with_edits_selection_and_numbering(self):
        w = self.w
        files = [self.comic("Archivo"), self.comic("Número")]
        w._add_paths(files)
        w.start_number.setValue(5)
        w.increment.setValue(2)
        w.number()
        w.table.selectRow(1)
        w.common_table.item(4, 1).setText("Annual")
        w.output_directory.setText(str(self.root))
        w.auto_columns.setChecked(False)
        for language in ("en", "es", "en"):
            self.switch(language)
            self.assertEqual(w.table.selectionModel().selectedRows()[0].row(), 1)
            self.assertEqual([x.proposed_number for x in w.collection.items], [5, 7])
            self.assertEqual(w.common_table.item(0, 1).text(), "Serie")
            self.assertEqual(w.common_table.item(4, 1).text(), "Annual")
            self.assertEqual(w.collection.items[0].pending_changes, {})
            self.assertEqual(w.output_directory.text(), str(self.root))
            self.assertFalse(w.auto_columns.isChecked())
        self.assertEqual(w.common_table.item(4, 2).text(), "Pending · Shared")
        self.assertEqual(w.table_model.index(0, 0).data(), "Archivo.cbz")
        self.assertEqual(w.table_model.index(1, 5).data(), "Loaded · Pending changes")

    def test_error_keeps_source_data_and_switches_language(self):
        w = self.w
        w._add_paths([self.comic("error", "<ComicInfo><Serie/><Serie/></ComicInfo>"),
                      self.comic("missing", None)])
        self.switch("en")
        self.assertEqual(w.table_model.index(0, 5).data(), "Error: Duplicate field: Serie")
        self.assertEqual(w.table_model.index(1, 5).data(), "No ComicInfo.xml")
        self.assertEqual(w.common_table.item(0, 2).text(), "Unavailable (read error)")
        self.switch("es")
        self.assertEqual(w.table_model.index(0, 5).data(), "Error: Campo duplicado: Serie")

    def test_export_after_switch(self):
        w = self.w
        original = self.comic("Título {1}")
        before = original.read_bytes()
        w._add_paths([original])
        w.set_field("Title", "Común {1}")
        self.switch("en")
        w.output_directory.setText(str(self.root))
        with patch.object(QMessageBox, "information") as success, patch.object(QMessageBox, "warning") as warn:
            w.export_button.click()
            self.assertTrue(w.export_worker.wait(10000))
            self.app.processEvents()
            warn.assert_not_called()
            self.assertEqual(success.call_args.args[1], "Copies created")
        result = read_cbz(self.root / self.root.name / original.name)
        self.assertEqual(result.metadata, {"Series": "Serie", "Title": "Común {1}"})
        self.assertEqual(original.read_bytes(), before)

    def test_export_error_in_english(self):
        w = self.w
        w._add_paths([self.comic("Serie {2}", "<Other/>")])
        self.switch("en")
        w.output_directory.setText(str(self.root))
        with patch.object(QMessageBox, "warning") as warning:
            w.export_button.click()
            self.assertTrue(w.export_worker.wait(10000))
            self.app.processEvents()
            self.assertEqual(warning.call_args.args[1], "Export incomplete")
            self.assertIn("Cannot export Serie {2}.cbz: Error: The root element must be ComicInfo",
                          warning.call_args.args[2])

    def test_matching_placeholders(self):
        def fields(string):
            return [key for _, key, _, _ in Formatter().parse(string) if key is not None]
        for es, en in EN.items():
            self.assertEqual(fields(es), fields(en), es)
