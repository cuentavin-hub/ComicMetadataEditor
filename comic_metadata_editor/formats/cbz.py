"""Lee únicamente ComicInfo.xml desde un ZIP, sin extraerlo al disco."""

from comic_metadata_editor.i18n import error_message

from pathlib import Path, PurePosixPath
from xml.etree.ElementTree import ParseError
from zipfile import BadZipFile, ZipFile
from zlib import error as ZlibError

from comic_metadata_editor.metadata.comic_info import parse_comic_info
from comic_metadata_editor.models.comic import ComicItem

MAX_XML_SIZE = 2 * 1024 * 1024


def is_comic_info(filename: str) -> bool:
    return PurePosixPath(filename).name.casefold() == "comicinfo.xml"


def read_xml(archive: ZipFile) -> bytes | None:
    candidates = [entry for entry in archive.infolist()
                  if not entry.is_dir() and is_comic_info(entry.filename)]
    root_entries = [entry for entry in candidates if "/" not in entry.filename]
    candidates = root_entries or candidates
    if not candidates:
        return None
    if len(candidates) != 1:
        raise ValueError("Hay varios ComicInfo.xml; no se puede elegir uno")
    entry = candidates[0]
    if entry.file_size > MAX_XML_SIZE:
        raise ValueError("ComicInfo.xml supera el límite de 2 MiB")
    with archive.open(entry, "r") as source:
        data = source.read(MAX_XML_SIZE + 1)
    if len(data) > MAX_XML_SIZE:
        raise ValueError("ComicInfo.xml supera el límite de 2 MiB")
    return data


def read_cbz(path: Path) -> ComicItem:
    item = ComicItem(path)
    try:
        with ZipFile(path, "r") as archive:
            data = read_xml(archive)
            if data is None:
                item.read_status = "Sin ComicInfo.xml"
                return item
            item.metadata = parse_comic_info(data)
        item.read_status = "Leído"
    except (OSError, BadZipFile, ParseError, ValueError, RuntimeError,
            NotImplementedError, EOFError, ZlibError) as error:
        item.read_error = error_message(error)
        item.read_status = str(item.status_message())
    return item
