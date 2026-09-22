"""Metadatos leídos y propuestas independientes del archivo original."""

from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class ComicItem:
    path: Path
    proposed_number: int | None = None
    metadata: dict[str, str] = field(default_factory=dict)
    read_status: str = "Sin leer"
    pending_changes: dict[str, str] = field(default_factory=dict)

    @property
    def effective_metadata(self) -> dict[str, str]:
        values = self.metadata | self.pending_changes
        if self.proposed_number is not None:
            values["Number"] = str(self.proposed_number)
        return values
