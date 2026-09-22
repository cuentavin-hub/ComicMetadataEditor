"""Exportaciones reales sobre CBZ sintéticos y comprobación de originales."""

import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory, gettempdir
import unittest
from unittest.mock import patch
from xml.etree import ElementTree
from zipfile import ZipFile

from comic_metadata_editor.formats.cbz import read_cbz
from comic_metadata_editor.services.export import ExportError, export_copies


class ExportTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.source = self.root / "originales"
        self.source.mkdir()
        self.destination = self.root / "salida"
        self.destination.mkdir()

    def tearDown(self):
        root = self.root.resolve()
        base = Path(gettempdir()).resolve()
        assert root.is_relative_to(base) and root != base
        self.temp.cleanup()

    def cbz(self, name="comic.cbz", xml=None):
        path = self.source / name
        with ZipFile(path, "w") as archive:
            archive.comment = b"comentario del archivo"
            archive.writestr("images/", b"")
            archive.writestr("images/001.jpg", b"imagen original" * 1000)
            archive.writestr("extra.txt", b"contenido adicional")
            if xml is not None:
                archive.writestr("metadata/ComicInfo.xml", xml)
        return path

    def digest(self, path):
        return hashlib.sha256(path.read_bytes()).hexdigest()

    def test_changes_preserve_original_images_pages_and_other_fields(self):
        path = self.cbz(xml='<ComicInfo><Series>Anterior</Series><Writer>Ana</Writer>'
                       '<Summary>Texto</Summary><Custom>Dato</Custom>'
                       '<Pages><Page Image="0" Type="FrontCover"/></Pages></ComicInfo>')
        before = self.digest(path)
        item = read_cbz(path)
        item.pending_changes = {"Series": "Nueva & edición", "Summary": ""}
        item.proposed_number = 5
        folder = export_copies([item], self.destination)
        self.assertEqual(folder, self.destination / "originales")
        self.assertEqual(before, self.digest(path))
        with ZipFile(folder / path.name) as result, ZipFile(path) as original:
            self.assertIsNone(result.testzip())
            self.assertEqual(result.comment, original.comment)
            for name in ("images/", "images/001.jpg", "extra.txt"):
                self.assertEqual(result.read(name), original.read(name))
            self.assertNotIn("metadata/ComicInfo.xml", result.namelist())
            self.assertEqual(result.namelist().count("ComicInfo.xml"), 1)
            root = ElementTree.fromstring(result.read("ComicInfo.xml"))
            self.assertEqual(root.findtext("Series"), "Nueva & edición")
            self.assertEqual(root.findtext("Number"), "5")
            self.assertEqual(root.findtext("Writer"), "Ana")
            self.assertEqual(root.findtext("Custom"), "Dato")
            self.assertEqual(root.findtext("Summary"), "")
            self.assertEqual(root.find("Pages/Page").attrib, {"Image": "0", "Type": "FrontCover"})
        again = export_copies([item], self.destination)
        self.assertEqual(again, self.destination / "originales (2)")
        self.assertNotEqual(folder, again)
        self.assertTrue((folder / path.name).exists())

    def test_missing_xml_is_created_even_in_original_parent(self):
        path = self.cbz()
        before = self.digest(path)
        item = read_cbz(path)
        item.pending_changes = {"Title": "Título nuevo"}
        folder = export_copies([item], self.source)
        self.assertNotEqual(folder, self.source)
        self.assertEqual(read_cbz(folder / path.name).metadata["Title"], "Título nuevo")
        self.assertEqual(before, self.digest(path))

    def test_duplicate_names_and_read_errors_are_rejected(self):
        item = read_cbz(self.cbz())
        with self.assertRaises(ExportError):
            export_copies([item, item], self.destination)
        item.read_status = "Error: XML inválido"
        with self.assertRaises(ExportError):
            export_copies([item], self.destination)
        self.assertEqual(list(self.destination.iterdir()), [])

    def test_failed_write_removes_partial_and_preserves_original(self):
        path = self.cbz()
        before = self.digest(path)
        with patch("comic_metadata_editor.services.export.copyfileobj", side_effect=OSError("Disco lleno")):
            with self.assertRaisesRegex(ExportError, "Copias completadas: 0/1"):
                export_copies([read_cbz(path)], self.destination)
        self.assertEqual(before, self.digest(path))
        self.assertEqual(list(self.destination.rglob("*.partial")), [])
        self.assertEqual(list(self.destination.rglob("*.cbz")), [])

    def test_invalid_xml_change_does_not_create_cbz(self):
        item = read_cbz(self.cbz())
        item.pending_changes = {"Title": "No válido\x01"}
        with self.assertRaises(ExportError):
            export_copies([item], self.destination)
        self.assertEqual(list(self.destination.rglob("*.cbz")), [])

    def test_multiple_origins_with_same_names_do_not_collide(self):
        first = self.cbz()
        second_dir = self.root / "otra" / "originales"
        second_dir.mkdir(parents=True)
        second = second_dir / first.name
        second.write_bytes(first.read_bytes())
        result = export_copies([read_cbz(first), read_cbz(second)], self.destination)
        self.assertEqual(result, self.destination)
        self.assertTrue((self.destination / "originales" / first.name).is_file())
        self.assertTrue((self.destination / "originales (2)" / second.name).is_file())

    def test_destination_containing_original_folder_does_not_overwrite(self):
        path = self.cbz()
        before = self.digest(path)
        folder = export_copies([read_cbz(path)], self.root)
        self.assertEqual(folder, self.root / "originales (2)")
        self.assertEqual(self.digest(path), before)


if __name__ == "__main__":
    unittest.main()
