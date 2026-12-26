"""Render two real Qt windows using synthetic data, without reading user files.
Run from the root of the source tree with python -m tools.screenshots.
"""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from zipfile import ZipFile

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PySide6.QtCore import QSettings, QItemSelectionModel
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication
from comic_metadata_editor.ui.main_window import MainWindow


def sample(folder, name, number, title, fmt=""):
    xml = ET.Element("ComicInfo")
    for key, value in dict(Series="El faro", Title=title, Number=number,
                           Volume="2024", Format=fmt, Year="2024", Writer="Eva Mar",
                           Penciller="Leo Sáez", Publisher="Ediciones Bruma", LanguageISO="es").items():
        if value:
            ET.SubElement(xml, key).text = str(value)
    with ZipFile(folder / (name + ".cbz"), "w") as archive:
        archive.writestr("ComicInfo.xml", ET.tostring(xml, encoding="utf-8"))


def capture(app, language):
    app.setStyle("Fusion")
    app.setFont(QFont("DejaVu Sans", 10))
    out = Path("docs/images")
    out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as temp:
        folder = Path(temp) / "El faro"
        folder.mkdir()
        window = MainWindow(QSettings(str(folder.parent / "test.ini"), QSettings.Format.IniFormat))
        window.language_combo.setCurrentIndex(window.language_combo.findData(language))
        window.resize(1450, 824)
        window.show()
        window.splitter.setSizes([540, 890])
        window.common_table.setColumnWidth(2, 269)
        window.output_directory.setText(r"D:\Kavita\Revisados")
        def load():
            window._add_paths(folder.glob("*.cbz"))
            # Replace just the temporary directory shown in the demo data.
            for comic in window.collection.items:
                comic.path = Path("Comics") / "El faro" / comic.path.name
            window.table.resizeColumnsToContents()
        def save(name):
            app.processEvents()
            window.table.resizeColumnsToContents()
            app.processEvents()
            assert window.table.horizontalScrollBar().maximum() == 0
            assert window.grab().save(str(out / (language + "-" + name)))
        titles = ["La costa", "El eco", "La boya", "Calma", "Niebla", "El mapa",
                  "El canal", "La isla", "El muelle", "Marea alta", "La señal", "Regreso"]
        for n, title in enumerate(titles, 1):
            sample(folder, f"El faro {n:02}", None, title)
        load()
        window.number_button.click()
        save("numbering.png")
        window.clear()
        for n, title in enumerate(titles, 1):
            sample(folder, f"El faro {n:02}", n, title)
        for n, title in enumerate(["Bajamar", "Mar adentro"], 1):
            sample(folder, f"El faro Annual {n:02}", n, title)
        load()
        sel = window.table.selectionModel()
        flags = QItemSelectionModel.SelectionFlag
        for row in (12, 13):
            sel.select(window.table_model.index(row, 0), flags.Select | flags.Rows)
        window.common_table.item(4, 1).setText("Annual")
        window.table.setFocus()
        assert sum(bool(c.pending_changes) for c in window.collection.items) == 2
        save("annuals.png")
        window.close()


if __name__ == "__main__":
    app = QApplication([])
    for language in ("es", "en"):
        capture(app, language)
