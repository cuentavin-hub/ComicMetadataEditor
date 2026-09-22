"""Comparación literal de campos entre todos los elementos del ámbito actual."""

from dataclasses import dataclass

from comic_metadata_editor.models.comic import ComicItem

DEFAULT_FIELDS = (
    "Series", "Title", "Number", "Volume", "Format", "Count", "Year", "Month", "Day",
    "Writer", "Penciller", "Inker", "Colorist", "Letterer", "CoverArtist",
    "Editor", "Publisher", "Imprint", "Genre", "LanguageISO", "Summary",
)


@dataclass(frozen=True)
class CommonField:
    name: str
    value: str
    state: str


def common_fields(items: list[ComicItem]) -> list[CommonField]:
    if not items:
        return []
    names = dict.fromkeys(DEFAULT_FIELDS)
    for item in items:
        names.update(dict.fromkeys(item.effective_metadata))
    result = []
    for name in names:
        values = [item.effective_metadata.get(name, "") for item in items]
        if any(item.read_status.startswith("Error:") for item in items):
            value, state = "", "No verificable: error de lectura"
        elif all(value == "" for value in values):
            value, state = "", "Sin valor"
        elif all(value == values[0] for value in values):
            value, state = values[0], "Común"
        else:
            value, state = "", "Valores distintos o ausentes"
        result.append(CommonField(name, value, state))
    return result
