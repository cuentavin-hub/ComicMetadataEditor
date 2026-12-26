"""Lectura CBR con UnRAR y actualización exclusiva de copias con RAR."""

from comic_metadata_editor.i18n import error_message, Message

import os
from pathlib import Path
from shutil import which
import subprocess
from uuid import uuid4

import rarfile

from comic_metadata_editor.formats.cbz import MAX_XML_SIZE, is_comic_info, read_xml
from comic_metadata_editor.metadata.comic_info import parse_comic_info, updated_xml
from comic_metadata_editor.models.comic import ComicItem


def find_tool(name: str) -> str:
    found = which(name)
    if found:
        return found
    for base in (os.environ.get("ProgramFiles"), os.environ.get("ProgramFiles(x86)")):
        if base:
            candidate = Path(base) / "WinRAR" / f"{name}.exe"
            if candidate.is_file():
                return str(candidate)
    raise ValueError(Message("No se encuentra {}. Instala WinRAR o añade su carpeta al PATH.", (name,)))


def open_cbr(path: Path):
    rarfile.UNRAR_TOOL = find_tool("UnRAR")
    archive = rarfile.RarFile(path, errors="strict")
    try:
        if archive.needs_password():
            raise ValueError("Los CBR protegidos con contraseña no están soportados")
        if len(archive.volumelist()) != 1:
            raise ValueError("Los CBR divididos en varios volúmenes no están soportados")
    except Exception:
        archive.close()
        raise
    return archive


def read_cbr(path: Path) -> ComicItem:
    item = ComicItem(path)
    try:
        with open_cbr(path) as archive:
            data = read_xml(archive)
            if data is None:
                item.read_status = "Sin ComicInfo.xml"
            else:
                item.metadata = parse_comic_info(data)
                item.read_status = "Leído"
    except Exception as error:
        item.read_error = error_message(error)
        item.read_status = str(item.status_message())
    return item


def run_rar(command: str, archive: Path, files: list[str], working: Path) -> None:
    result = subprocess.run(
        [find_tool("Rar"), command, "-cfg-", "-idq", "-y", "-r-",
         f"-w{working}", "--", str(archive), *files],
        cwd=working, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, text=True, errors="replace", timeout=600,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    if result.returncode != 0:
        raise ValueError(Message("RAR falló ({}): {}", (result.returncode, result.stdout.strip())))


def update_cbr_copy(path: Path, changes: dict[str, str]) -> None:
    """Recibe SOLO una copia temporal ya creada por el exportador."""
    with open_cbr(path) as archive:
        xml = updated_xml(read_xml(archive), changes)
        names = [entry.filename for entry in archive.infolist()
                 if not entry.is_dir() and is_comic_info(entry.filename)]
    if len(xml) > MAX_XML_SIZE:
        raise ValueError("El XML resultante supera el límite de 2 MiB")
    if any(any(character in name for character in "*?@\r\n") for name in names):
        raise ValueError("La ruta de ComicInfo.xml contiene caracteres no admitidos por RAR")
    working = path.parent / f"rar_work_{uuid4().hex}"
    working.mkdir(exist_ok=False)
    xml_path = working / "ComicInfo.xml"
    try:
        xml_path.write_bytes(xml)
        # Solo elimina entradas de metadatos de la copia temporal.
        for name in names:
            run_rar("d", path, [name.replace("/", os.sep)], working)
        run_rar("a", path, ["ComicInfo.xml"], working)
        run_rar("t", path, [], working)
        with open_cbr(path) as archive:
            if read_xml(archive) != xml:
                raise ValueError("No se ha podido verificar el XML de la copia CBR")
    finally:
        xml_path.unlink(missing_ok=True)
        # No se hace borrado recursivo: posibles restos de RAR quedan en la salida.
        if not any(working.iterdir()):
            working.rmdir()
