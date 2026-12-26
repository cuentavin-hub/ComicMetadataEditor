"""Exportación exclusiva a una carpeta nueva; los originales se abren solo en lectura."""

from comic_metadata_editor.i18n import Message, error_message

from collections.abc import Callable
from copy import copy
from pathlib import Path
from shutil import copyfileobj
from uuid import uuid4
from zipfile import ZIP_DEFLATED, ZipFile

from comic_metadata_editor.formats.cbz import MAX_XML_SIZE, is_comic_info, read_xml
from comic_metadata_editor.formats.cbr import find_tool, update_cbr_copy
from comic_metadata_editor.metadata.comic_info import updated_xml
from comic_metadata_editor.models.comic import ComicItem


class ExportError(Exception):
    """Error que incluye la ubicación de cualquier copia completada."""


def create_output_folder(destination: Path, source: Path) -> Path:
    name = source.name or "Comics"
    suffix = 1
    while True:
        folder = destination / (name if suffix == 1 else f"{name} ({suffix})")
        try:
            folder.mkdir(exist_ok=False)
            return folder
        except FileExistsError:
            suffix += 1


def export_copies(items: list[ComicItem], destination: Path,
                  progress: Callable[[int, int], None] | None = None) -> Path:
    if not items:
        raise ExportError("No hay cómics para exportar")
    destination = destination.resolve(strict=True)
    if not destination.is_dir():
        raise ExportError("El destino debe ser una carpeta")
    names: set[tuple[Path, str]] = set()
    for item in items:
        if item.path.suffix.lower() not in {".cbz", ".cbr"}:
            raise ExportError("Solo se pueden exportar archivos CBZ o CBR")
        if item.path.suffix.lower() == ".cbr":
            find_tool("Rar")
        identity = (item.path.resolve().parent, item.path.name.casefold())
        if identity in names:
            raise ExportError(Message("Hay varios cómics llamados {}. Retira uno de la lista para evitar colisiones.", (item.path.name,)))
        names.add(identity)
        if item.read_status.startswith("Error:"):
            raise ExportError(Message("No se puede exportar {}: {}", (item.path.name, item.status_message())))

    folders: dict[Path, Path] = {}
    completed = 0
    for item in items:
        source_folder = item.path.resolve().parent
        if source_folder not in folders:
            folders[source_folder] = create_output_folder(destination, source_folder)
        folder = folders[source_folder]
        target = folder / item.path.name
        partial = folder / (f"{uuid4().hex}.partial.rar" if item.path.suffix.lower() == ".cbr"
                            else f"{uuid4().hex}.partial")
        owns_partial = False
        try:
            # La comprobación es adicional a mkdir exclusivo y creación exclusiva.
            if item.path.resolve() == target.resolve() or target.exists():
                raise ExportError("El destino coincide con un archivo existente")
            changes = dict(item.pending_changes)
            if item.proposed_number is not None:
                changes["Number"] = str(item.proposed_number)
            if item.path.suffix.lower() == ".cbr":
                with partial.open("xb") as output:
                    owns_partial = True
                    with item.path.open("rb") as source:
                        copyfileobj(source, output, length=1024 * 1024)
                update_cbr_copy(partial, changes)
            else:
                with ZipFile(item.path, "r") as source:
                    xml = updated_xml(read_xml(source), changes)
                    if len(xml) > MAX_XML_SIZE:
                        raise ExportError("El XML resultante supera el límite de 2 MiB")
                    with partial.open("xb") as output:
                        owns_partial = True
                        with ZipFile(output, "w", compression=ZIP_DEFLATED, allowZip64=True) as archive:
                            archive.comment = source.comment
                            for entry in source.infolist():
                                if not entry.is_dir() and is_comic_info(entry.filename):
                                    continue
                                # Flujo por bloques: no carga todas las imágenes en memoria.
                                with source.open(entry, "r") as reader:
                                    with archive.open(copy(entry), "w", force_zip64=True) as writer:
                                        copyfileobj(reader, writer, length=1024 * 1024)
                            archive.writestr("ComicInfo.xml", xml)
            # En Windows rename rechaza un destino existente; nunca usamos replace.
            partial.rename(target)
            completed += 1
            if progress:
                progress(completed, len(items))
        except Exception as error:
            if owns_partial and partial.exists():
                partial.unlink()
            raise ExportError(Message(
                "No se pudo exportar {}: {}\nCopias completadas: {}/{}.\nCarpetas: {}\n"
                "Los originales no se han modificado.",
                (item.path.name, error_message(error), completed, len(items),
                 ", ".join(str(output) for output in folders.values())),
            )) from error
    return next(iter(folders.values())) if len(folders) == 1 else destination
