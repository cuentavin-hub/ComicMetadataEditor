"""Metadatos leídos y propuestas independientes del archivo original."""

from comic_metadata_editor.i18n import Message

from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class ComicItem:
    path: Path
    proposed_number: int | None = None
    metadata: dict[str, str] = field(default_factory=dict)
    read_status: str = "Sin leer"
    pending_changes: dict[str, str] = field(default_factory=dict)

    read_error: Message | None = None

    def status_message(self):
        return Message("Error: {}", (self.read_error,)) if self.read_error else Message(self.read_status)

    @property
    def effective_metadata(self) -> dict[str, str]:
        values = self.metadata | self.pending_changes
        if self.proposed_number is not None:
            values["Number"] = str(self.proposed_number)
        return values
