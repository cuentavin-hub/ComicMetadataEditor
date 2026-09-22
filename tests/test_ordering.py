"""Orden natural y movimientos que mantienen los cambios ligados al cómic."""

import os
from pathlib import Path
import unittest
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QItemSelectionModel
from PySide6.QtWidgets import QApplication

from comic_metadata_editor.models.comic import ComicItem
from comic_metadata_editor.services.collection import ComicCollection
from comic_metadata_editor.ui.main_window import MainWindow


class OrderingTests(unittest.TestCase):
    def add(self, collection, names):
        with patch("pathlib.Path.is_file", return_value=True), \
             patch("comic_metadata_editor.services.collection.read_cbz", side_effect=ComicItem), \
             patch("comic_metadata_editor.services.collection.read_cbr", side_effect=ComicItem):
            collection.add_paths(Path(name) for name in names)

    def test_natural_load_and_preserve_manual_order(self):
        collection = ComicCollection()
        self.add(collection, ["Serie 10.cbz", "Serie 2.cbr", "Serie 1.cbz"])
        self.assertEqual([item.path.name for item in collection.items],
                         ["Serie 1.cbz", "Serie 2.cbr", "Serie 10.cbz"])
        self.add(collection, ["Serie 3.cbz"])
        self.assertEqual(collection.items[2].path.name, "Serie 3.cbz")
        first = collection.items[0]
        first.pending_changes["Title"] = "Editado"
        first.proposed_number = 7
        self.assertEqual(collection.move_rows([0], 1), [1])
        self.assertIs(collection.items[1], first)
        self.add(collection, ["Serie 0.cbz"])
        self.assertIs(collection.items[1], first)
        self.assertEqual(first.proposed_number, 7)
        self.assertEqual(first.pending_changes["Title"], "Editado")
        self.assertEqual(collection.items[-1].path.name, "Serie 0.cbz")
        collection.clear()
        self.assertFalse(collection.manual_order)

    def test_multiple_rows_boundaries_and_numbering(self):
        collection = ComicCollection()
        collection.items = [ComicItem(Path(f"{n}.cbz")) for n in range(6)]
        self.assertEqual(collection.move_rows([1, 2, 4], -1), [0, 1, 3])
        self.assertEqual([item.path.stem for item in collection.items], ["1", "2", "0", "4", "3", "5"])
        self.assertEqual(collection.move_rows([0, 1, 3], -1), [0, 1, 3])
        self.assertEqual(collection.move_rows([0, 1, 3], 1), [1, 2, 4])
        self.assertEqual([item.path.stem for item in collection.items], list("012345"))
        self.assertEqual(collection.move_rows([5], 1), [5])
        collection.move_rows([2], -1)
        collection.number(10, 2)
        self.assertEqual(collection.items[1].path.stem, "2")
        self.assertEqual(collection.items[1].proposed_number, 12)

    def test_buttons_keep_multi_selection_and_enforce_edges(self):
        app = QApplication.instance() or QApplication([])
        window = MainWindow()
        window._change_collection(lambda: self.add(window.collection, [f"Serie {n}.cbz" for n in (10, 3, 2, 1)]))
        selection = window.table.selectionModel()
        for row in (1, 2):
            selection.select(window.table_model.index(row, 0),
                             QItemSelectionModel.SelectionFlag.Select | QItemSelectionModel.SelectionFlag.Rows)
        window.move_up_button.click()
        self.assertEqual(sorted(index.row() for index in selection.selectedRows()), [0, 1])
        self.assertFalse(window.move_up_button.isEnabled())
        self.assertEqual([item.path.name for item in window.collection.items],
                         ["Serie 2.cbz", "Serie 3.cbz", "Serie 1.cbz", "Serie 10.cbz"])
        window.move_down_button.click()
        self.assertEqual(sorted(index.row() for index in selection.selectedRows()), [1, 2])
        window.move_down_button.click()
        self.assertFalse(window.move_down_button.isEnabled())
        window.close()
