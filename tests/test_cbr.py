"""Pruebas CBR reales con el RAR/UnRAR instalado, sin cómics del usuario."""

import hashlib
import os
from pathlib import Path
from tempfile import TemporaryDirectory, gettempdir
import unittest
from zipfile import ZipFile

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QMimeData, QPoint, QPointF, Qt, QUrl
from PySide6.QtGui import QDragEnterEvent, QDragMoveEvent, QDropEvent
from PySide6.QtWidgets import QApplication

from comic_metadata_editor.formats.cbr import find_tool, open_cbr, read_cbr, run_rar
from comic_metadata_editor.services.export import export_copies
from comic_metadata_editor.ui.main_window import MainWindow


class CbrTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            find_tool("Rar")
            find_tool("UnRAR")
        except ValueError as error:
            raise unittest.SkipTest(str(error))
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.temp = TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        resolved = self.root.resolve()
        base = Path(gettempdir()).resolve()
        assert resolved.is_relative_to(base) and resolved != base
        self.temp.cleanup()

    def make_cbr(self, xml=True):
        working = self.root / "contenido"
        working.mkdir()
        (working / "pagina.jpg").write_bytes(b"imagen original" * 1000)
        files = ["pagina.jpg"]
        if xml:
            (working / "metadata").mkdir()
            (working / "metadata" / "ComicInfo.xml").write_text(
                '<ComicInfo><Series>Serie</Series><Writer>Ana</Writer>'
                '<Pages><Page Image="0"/></Pages></ComicInfo>', encoding="utf-8")
            files.append("metadata/ComicInfo.xml")
        archive = self.root / "cómic con espacios.CBR"
        run_rar("a", archive, files, working)
        return archive

    def test_read_edit_export_preserves_rar_and_original(self):
        path = self.make_cbr()
        before = hashlib.sha256(path.read_bytes()).hexdigest()
        item = read_cbr(path)
        self.assertEqual(item.read_status, "Leído")
        self.assertEqual(item.metadata["Series"], "Serie")
        item.pending_changes = {"Series": "Editada"}
        item.proposed_number = 4
        folder = export_copies([item], self.root)
        result = folder / path.name
        self.assertTrue(result.read_bytes().startswith(b"Rar!"))
        self.assertEqual(read_cbr(result).metadata["Series"], "Editada")
        self.assertEqual(read_cbr(result).metadata["Number"], "4")
        self.assertEqual(read_cbr(result).metadata["Writer"], "Ana")
        with open_cbr(result) as archive, open_cbr(path) as source:
            self.assertEqual(archive.read("pagina.jpg"), source.read("pagina.jpg"))
            self.assertIn(b"<Pages>", archive.read("ComicInfo.xml"))
            self.assertNotIn("metadata/ComicInfo.xml", archive.namelist())
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), before)

    def test_missing_xml_is_created(self):
        path = self.make_cbr(xml=False)
        item = read_cbr(path)
        self.assertEqual(item.read_status, "Sin ComicInfo.xml")
        item.pending_changes = {"Title": "Nuevo título"}
        folder = export_copies([item], self.root)
        self.assertEqual(read_cbr(folder / path.name).metadata["Title"], "Nuevo título")

    def test_mixed_drop_and_duplicates(self):
        cbr = self.make_cbr()
        cbz = self.root / "otro.cbz"
        with ZipFile(cbz, "w") as archive:
            archive.writestr("ComicInfo.xml", "<ComicInfo><Series>Serie</Series></ComicInfo>")
        window = MainWindow()
        window.show()
        self.app.processEvents()
        mime = QMimeData()
        mime.setUrls([QUrl.fromLocalFile(str(path)) for path in (cbr, cbz, cbr)]
                     + [QUrl("https://example.com/remoto.cbr")])
        actions = Qt.DropAction.CopyAction | Qt.DropAction.MoveAction
        enter = QDragEnterEvent(QPoint(20, 20), actions, mime,
                                Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier)
        self.app.sendEvent(window.table.viewport(), enter)
        self.assertTrue(enter.isAccepted())
        move = QDragMoveEvent(QPoint(20, 20), actions, mime,
                              Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier)
        self.app.sendEvent(window.table.viewport(), move)
        self.assertTrue(move.isAccepted())
        drop = QDropEvent(QPointF(20, 20), actions, mime,
                          Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier)
        self.app.sendEvent(window.table.viewport(), drop)
        self.assertTrue(drop.isAccepted())
        self.assertEqual(drop.dropAction(), Qt.DropAction.CopyAction)
        self.assertEqual(window.table_model.rowCount(), 2)
        self.assertTrue(all(item.metadata["Series"] == "Serie" for item in window.collection.items))
        window.close()

    def test_invalid_cbr_reports_error(self):
        path = self.root / "invalid.cbr"
        path.write_bytes(b"not a RAR")
        self.assertTrue(read_cbr(path).read_status.startswith("Error:"))
