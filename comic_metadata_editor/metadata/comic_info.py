"""Lectura y actualización del XML en memoria; conserva campos no editados."""

from comic_metadata_editor.i18n import Message

from xml.etree import ElementTree


def parse_comic_info(data: bytes) -> dict[str, str]:
    root = ElementTree.fromstring(data)
    if root.tag != "ComicInfo":
        raise ValueError("El elemento raíz no es ComicInfo")
    fields: dict[str, str] = {}
    for child in root:
        # Pages contiene estructuras, no un campo de texto editable en común.
        if len(child) or child.tag == "Pages":
            continue
        if child.tag in fields:
            raise ValueError(Message("Campo duplicado: {}", (child.tag,)))
        fields[child.tag] = (child.text or "").strip()
    return fields


def updated_xml(original: bytes | None, changes: dict[str, str]) -> bytes:
    if original is None:
        root = ElementTree.Element("ComicInfo")
    else:
        parse_comic_info(original)
        parser = ElementTree.XMLParser(target=ElementTree.TreeBuilder(insert_comments=True))
        root = ElementTree.fromstring(original, parser=parser)
    for name, value in changes.items():
        if name == "Pages":
            raise ValueError("Pages no es un campo de texto")
        matches = [child for child in root if child.tag == name]
        if any(len(child) for child in matches):
            raise ValueError(Message("El campo {} contiene una estructura que no se puede reemplazar", (name,)))
        if matches:
            element = matches[0]
        else:
            element = ElementTree.SubElement(root, name)
        element.text = value
    result = ElementTree.tostring(root, encoding="utf-8", xml_declaration=True)
    # Detecta caracteres de control o nombres inválidos antes de generar un CBZ.
    parse_comic_info(result)
    return result
