"""Carga de metadatos y operaciones en memoria, sin escritura en disco."""

from collections.abc import Iterable
from pathlib import Path
import re

from comic_metadata_editor.models.comic import ComicItem
from comic_metadata_editor.formats.cbz import read_cbz
from comic_metadata_editor.formats.cbr import read_cbr


def natural_name_key(path: Path):
    """Compara los grupos numéricos como números: 1, 2, 10."""
    return tuple((1, int(part)) if part.isdecimal() else (0, part)
                 for part in re.split(r"(\d+)", path.name.casefold()))


class ComicCollection:
    def __init__(self) -> None:
        self.items: list[ComicItem] = []
        self.manual_order = False

    def add_paths(self, paths: Iterable[Path]) -> int:
        known = {item.path for item in self.items}
        added = 0
        for path in sorted(paths, key=natural_name_key):
            path = path.resolve()
            if path.suffix.lower() not in {".cbz", ".cbr"} or not path.is_file() or path in known:
                continue
            reader = read_cbr if path.suffix.lower() == ".cbr" else read_cbz
            self.items.append(reader(path))
            known.add(path)
            added += 1
        if added and not self.manual_order:
            self.items.sort(key=lambda item: natural_name_key(item.path))
        return added

    def move_rows(self, rows: Iterable[int], direction: int) -> list[int]:
        selected = sorted(set(rows))
        if direction not in (-1, 1):
            raise ValueError("La dirección debe ser -1 o 1")
        if not selected:
            return []
        if selected[0] < 0 or selected[-1] >= len(self.items):
            raise IndexError("Fila fuera de la colección")
        if (direction == -1 and selected[0] == 0
                or direction == 1 and selected[-1] == len(self.items) - 1):
            return selected
        for row in selected if direction == -1 else reversed(selected):
            self.items[row], self.items[row + direction] = self.items[row + direction], self.items[row]
        self.manual_order = True
        return [row + direction for row in selected]

    def remove_rows(self, rows: Iterable[int]) -> None:
        for row in sorted(set(rows), reverse=True):
            del self.items[row]
        if not self.items:
            self.manual_order = False

    def clear(self) -> None:
        self.items.clear()
        self.manual_order = False

    def number(self, start: int, increment: int) -> None:
        for index, item in enumerate(self.items):
            item.proposed_number = start + index * increment
