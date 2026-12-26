"""Presentation strings. ComicInfo values and filenames never enter the catalogue."""
from dataclasses import dataclass

EN = {
    "Idioma": "Language",
    "Añadir archivos": "Add files",
    "Añadir carpeta": "Add folder",
    "Eliminar": "Remove",
    "Vaciar": "Clear list",
    "Ajuste automático de columnas": "Auto-fit columns",
    "Ajusta los anchos al contenido. Desmarca para arrastrar los bordes manualmente.":
        "Fit columns to their contents. Uncheck to resize them manually.",
    "Ajustar al contenido": "Fit to contents",
    "Ajusta todas las columnas una vez, conservando el modo manual.":
        "Fit all columns once and keep manual resizing enabled.",
    "↑ Subir": "↑ Move up",
    "↓ Bajar": "↓ Move down",
    "Mueve los archivos seleccionados una posición hacia arriba.": "Move selected files up one row.",
    "Mueve los archivos seleccionados una posición hacia abajo.": "Move selected files down one row.",
    "En modo manual, arrastra el borde de una columna o haz doble clic para ajustarla al contenido.":
        "In manual mode, drag a column border to resize it or double-click to fit the contents.",
    "Arrastra y suelta archivos CBZ o CBR sobre la lista para añadirlos.":
        "Drag and drop CBZ or CBR files onto the list to add them.",
    "Arrastra aquí archivos CBZ o CBR desde el Explorador para añadirlos.":
        "Drag CBZ or CBR files here from File Explorer.",
    "Campos comunes": "Common fields",
    "Campo": "Field", "Valor": "Value", "Estado": "Status",
    "Archivo": "File", "Carpeta": "Folder", "Número propuesto": "Proposed number",
    "Serie": "Series", "Número": "Number",
    "Doble clic en Valor para editar. Solo se aplican los campos que cambies.":
        "Double-click a Value cell to edit it. Only edited fields will change.",
    "Vaciar campo seleccionado": "Clear selected field",
    "Numeración": "Numbering",
    "Número inicial": "Starting number", "Incremento": "Step", "Numerar": "Number all files",
    "Aplica a toda la lista, en orden. Se guardará en las copias.":
        "Numbers the entire list in order. Only copies will be updated.",
    "Ubicación de salida": "Output folder",
    "Elige una carpeta de salida…": "Choose an output folder…",
    "Examinar…": "Browse…",
    "Se recuerda entre sesiones. Se crea una carpeta por origen; si existe, se añade (2), (3)…":
        "Saved between sessions. Each source gets a new folder. Existing names get (2), (3)…",
    "Descartar todos los cambios": "Discard all changes",
    "Exportar copias de toda la lista": "Export copies of all files",
    "Los originales se conservan. Los cambios se guardan únicamente en una carpeta nueva.":
        "Originals are preserved. Changes are saved only in a new folder.",
    "1 archivo en la lista": "1 file in the list",
    "{} archivos en la lista": "{} files in the list",
    "Los cambios se aplican al archivo seleccionado.": "Edits apply to the selected file.",
    "Los cambios se aplican al único archivo de la lista.": "Edits apply to the one file in the list.",
    "Los cambios se aplican a {} archivos seleccionados.": "Edits apply to {} selected files.",
    "Los cambios se aplican a {} archivos de la lista.": "Edits apply to all {} files in the list.",
    "Añade archivos CBZ o CBR para consultar sus metadatos.": "Add CBZ or CBR files to view their metadata.",
    "Pendiente": "Pending", "Cambios pendientes": "Pending changes",
    "Común": "Shared", "Sin valor": "Empty", "Valores distintos o ausentes": "Mixed or missing values",
    "No verificable: error de lectura": "Unavailable (read error)",
    "Sin leer": "Unread", "Leído": "Loaded", "Sin ComicInfo.xml": "No ComicInfo.xml",
    "No se ha podido recordar la ubicación de salida para la próxima sesión.":
        "Could not save the output folder for the next session.",
    "No se ha podido guardar el idioma.": "Could not save the language preference.",
    "Indica una carpeta de salida existente con su ruta completa.": "Enter the full path of an existing output folder.",
    "Exportando copias: {}/{}": "Exporting copies: {}/{}",
    "Exportando copias… Los originales se conservan.": "Exporting copies… Originals are preserved.",
    "No se completó la exportación": "Export incomplete",
    "Copias creadas": "Copies created",
    "Se ha exportado un cómic a la carpeta\n{}\n\nEl original permanece intacto.":
        "Exported one comic to\n{}\n\nThe original is unchanged.",
    "Se han exportado {} cómics a la carpeta\n{}\n\nLos originales permanecen intactos.":
        "Exported {} comics to\n{}\n\nThe originals are unchanged.",
    "Espera a que termine la exportación para cerrar la aplicación.": "Wait for the export to finish before closing.",
    "No se pudieron añadir los archivos": "Could not add files",
    "No se pudo abrir la carpeta": "Could not open folder",
    "Cómics (*.cbz *.cbr);;CBZ (*.cbz);;CBR (*.cbr)": "Comics (*.cbz *.cbr);;CBZ (*.cbz);;CBR (*.cbr)",
    "El elemento raíz no es ComicInfo": "The root element must be ComicInfo",
    "Campo duplicado: {}": "Duplicate field: {}",
    "Pages no es un campo de texto": "Pages is not a text field",
    "El campo {} contiene una estructura que no se puede reemplazar": "Field {} contains structured data and cannot be replaced",
    "No se encuentra {}. Instala WinRAR o añade su carpeta al PATH.": "Could not find {}. Install WinRAR or add its folder to PATH.",
    "Los CBR protegidos con contraseña no están soportados": "Password-protected CBR files are not supported",
    "Los CBR divididos en varios volúmenes no están soportados": "Multi-volume CBR files are not supported",
    "RAR falló ({}): {}": "RAR failed ({}): {}",
    "El XML resultante supera el límite de 2 MiB": "The updated XML exceeds the 2 MiB limit",
    "La ruta de ComicInfo.xml contiene caracteres no admitidos por RAR": "The ComicInfo.xml path contains characters unsupported by RAR",
    "No se ha podido verificar el XML de la copia CBR": "Could not verify the XML in the CBR copy",
    "Hay varios ComicInfo.xml; no se puede elegir uno": "Multiple ComicInfo.xml files found. Cannot choose one.",
    "ComicInfo.xml supera el límite de 2 MiB": "ComicInfo.xml exceeds the 2 MiB limit",
    "No hay cómics para exportar": "There are no comics to export",
    "El destino debe ser una carpeta": "The destination must be a folder",
    "Solo se pueden exportar archivos CBZ o CBR": "Only CBZ and CBR files can be exported",
    "Hay varios cómics llamados {}. Retira uno de la lista para evitar colisiones.":
        "More than one comic is named {}. Remove a duplicate to avoid a conflict.",
    "No se puede exportar {}: {}": "Cannot export {}: {}",
    "El destino coincide con un archivo existente": "The output file already exists",
    "No se pudo exportar {}: {}\nCopias completadas: {}/{}.\nCarpetas: {}\nLos originales no se han modificado.":
        "Could not export {}: {}\nCompleted copies: {}/{}.\nFolders: {}\nOriginals are unchanged.",
}


def translate(language, source, *args):
    template = EN.get(source, source) if language == "en" else source
    return template.format(*args) if args else template


@dataclass(frozen=True)
class Message:
    """Defer rendering until display, even for an error from a background worker."""
    source: str
    args: tuple = ()

    def render(self, language):
        values = (v.render(language) if isinstance(v, Message) else v for v in self.args)
        return translate(language, self.source, *values)

    def __str__(self):
        return self.render("es")


def error_message(error):
    # Keep third-party diagnostics literal, including braces in paths or XML.
    if len(error.args) == 1 and isinstance(error.args[0], Message):
        return error.args[0]
    return Message(str(error))
