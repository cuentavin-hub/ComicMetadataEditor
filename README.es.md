# Comic Metadata Editor

**Español** · [English](README.md) · Windows x64 · Interfaz en español e inglés

Revisa y edita el `ComicInfo.xml` de varios CBZ y CBR a la vez. Compara los campos de una serie, corrige las excepciones y exporta copias sin modificar los originales.

Desarrollé esta aplicación con ayuda de IA al organizar mi biblioteca de Kavita. Quería entender por qué algunos números anuales aparecían en otra serie. ComicTagger resulta muy útil para identificar números y buscar metadatos en internet. Mi editor está pensado para cuando ya sabes qué cómics van juntos y quieres ajustar sus datos en una misma tabla. Funciona sin conexión y sin claves de API.

## Empezar en Windows

- **Versión portátil** — Si tienes `ComicMetadataEditor-Windows-x64-ES-EN.zip`, extrae todo el ZIP y abre `ComicMetadataEditor.exe`. Mantén la carpeta `_runtime` junto al ejecutable. Incluye Python y las bibliotecas de Qt.
- **Código fuente** — La opción **Code → Download ZIP** de GitHub descarga el código. Sigue los pasos de [Ejecutar desde el código fuente](#ejecutar-desde-el-código-fuente).
- **Para CBR** — Instala [WinRAR](https://www.rarlab.com/download.htm) por separado. El programa busca `UnRAR.exe` y `Rar.exe` en las carpetas habituales de WinRAR y en el PATH. Para CBZ no hace falta WinRAR.

**Cambia de idioma** con el selector **Idioma** de la esquina superior derecha. La primera vez se abre en español. La aplicación recuerda tu elección y puedes cambiar entre español e inglés sin perder la selección, la numeración ni las ediciones pendientes. Los metadatos de los cómics conservan su idioma original.

## Agrupar los anuales con su serie

Imagina que tienes doce números de *El faro* y dos anuales. En uno de ellos figura `El faro Annual` como serie. Para preparar los archivos para una biblioteca **Comic (Flexible)** de Kavita, sigue estos pasos.

1. Arrastra los catorce cómics a la lista. También puedes usar **Añadir carpeta**.
2. Selecciona las catorce filas. En **Campos comunes**, haz doble clic en **Valor** junto a `Series` y escribe `El faro`.
3. Selecciona solo los dos anuales y escribe `Annual` en `Format`. Si su numeración propia es correcta, conserva `Number`. Para corregir un único número, selecciona su fila y edita ese campo.
4. Elige una carpeta con **Examinar…** y pulsa **Exportar copias de toda la lista**. Conviene revisar las copias fuera de las carpetas que escanea Kavita antes de incorporarlas a tu biblioteca.

![Solo los dos anuales seleccionados reciben el valor Annual en Format.](docs/images/es-annuals.png)

**La selección limita la edición de campos. Numerar y exportar afectan a toda la lista.** Si no seleccionas ninguna fila, los cambios de campos también se aplican a todos los archivos.

## Numerar una tanda

Carga únicamente los números que sigan una misma secuencia. Ordénalos con **Subir** y **Bajar**, indica el **Número inicial** y el **Incremento** y pulsa **Numerar**. Compara **Número propuesto** con **Número** antes de exportar.

![Doce entregas de El faro con la numeración propuesta del 1 al 12.](docs/images/es-numbering.png)

## Ejecutar desde el código fuente

Instala Python 3.13 para Windows. Clona el repositorio o descomprime el ZIP del código fuente y abre PowerShell en esa carpeta. Si el entorno ya está preparado, basta con ejecutar la última línea.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

No es necesario activar el entorno virtual. Consulta las dependencias en `requirements.txt` y la [documentación de rarfile](https://rarfile.readthedocs.io/).

## Controles y alcance de los cambios

- Ventana «Comic Metadata Editor» con una tabla inicialmente vacía.
- Añadir archivos permite seleccionar CBZ y CBR; añadir carpeta enumera ambos
  formatos directamente dentro de ella, sin recorrer subcarpetas.
- También puedes arrastrar uno o varios CBZ o CBR desde el Explorador de Windows
  sobre la lista, vacía o con elementos. Se omiten duplicados y otros formatos;
  los archivos originales no se mueven. Para carpetas, usa «Añadir carpeta».
- Los duplicados de una misma ruta se omiten. Se lee ComicInfo.xml de los cómics
  sin extraer archivos al disco. Se prioriza el XML de la raíz; si solo existe
  uno en una subcarpeta, se usa ese. Varios candidatos ambiguos muestran un error.
- Eliminar retira las filas seleccionadas; Vaciar limpia toda la lista.
- Al cargar se ordena por nombre sin distinguir mayúsculas, comparando los números
  por su valor: `Serie 1`, `Serie 2`, `Serie 10`.
- «↑ Subir» y «↓ Bajar» mueven una o varias filas seleccionadas y mantienen sus
  metadatos, propuestas y selección. Tras ordenar manualmente, las nuevas cargas
  se añaden al final, ordenadas entre sí, para respetar tu orden. Vaciar reinicia
  la ordenación automática.
- Numerar usa el orden actual. Mover filas no reasigna números ya propuestos;
  vuelve a pulsar «Numerar» si quieres recalcularlos según el nuevo orden.
- Panel izquierdo: campos comunes de los elementos seleccionados, o de toda
  la lista cuando no hay selección, y controles de numeración.
- Panel derecho: lista de cómics y botones. El separador permite ajustar anchos.
- Las columnas de archivos se ajustan al contenido automáticamente por defecto.
  Desmarca «Ajuste automático de columnas» para cambiar sus anchos arrastrando
  los bordes de las cabeceras. En modo manual, «Ajustar al contenido» ajusta todas
  una vez; un doble clic en un borde ajusta solo esa columna. Si el ancho total
  supera el panel, se puede usar el desplazamiento horizontal.
- Los campos muestran valores comunes, distintos o ausentes. La comparación
  usa texto, ignorando espacios exteriores. Un error de lectura impide confirmar
  valores comunes en el ámbito consultado. Doble clic en la columna Valor
  permite editar el campo para los archivos seleccionados o para toda la lista
  si no hay selección. Solo se cambian los campos editados expresamente.
  «Vaciar campo seleccionado» permite borrar su valor en las copias.
  Format está disponible incluso si el XML no lo incluye; para especiales de
  Kavita Comic (Flexible) admite valores como Annual, Special y One Shot.
- La tabla muestra serie, número original y estado de lectura. Los CBZ sin XML
  o dañados permanecen en la lista con su estado. No se leen imágenes ni Pages.
- Numerar propone números para toda la lista, en su orden actual, a partir del
  número inicial y el incremento. Los números se guardarán en las copias.
  Editar Number después de numerar sustituye la propuesta de los elementos
  afectados; volver a numerar aplica la nueva secuencia a toda la lista.
- Cerrar la aplicación descarta la lista y las propuestas.

**Los originales CBZ y CBR nunca se modifican, renombran ni eliminan.**
Los CBR cifrados y divididos en varios volúmenes no están soportados.

## Exportar copias

1. Añade los CBZ o CBR y rellena los campos que quieras cambiar en el panel izquierdo.
2. Revisa la selección y los estados «Pendiente». Puedes usar «Descartar todos
   los cambios» para recuperar los valores originales y quitar la numeración.
3. Configura «Ubicación de salida», escribiendo una ruta completa existente o
   usando «Examinar…». La ubicación se recuerda entre sesiones.
4. Pulsa «Exportar copias de toda la lista». No se vuelve a pedir el destino.
   Se crea una subcarpeta con el nombre de la carpeta de origen, con
   los cómics de la lista, conservando sus nombres y formatos. No se copian otros archivos
   ni subcarpetas del directorio original.

Si cargas cómics de varias carpetas, se crea una carpeta de salida por cada origen.
Las carpetas existentes nunca se reutilizan: se añade `(2)`, `(3)`, etc., también
cuando dos orígenes distintos tienen el mismo nombre. Por ejemplo, un archivo en
`D:\Comics\Batman\01.cbz` se exporta a `E:\Editados\Batman\01.cbz` si la ubicación
elegida es `E:\Editados`. Si Batman ya existe allí, se crea Batman (2).

Cada copia contiene un único ComicInfo.xml en la raíz. Se crea si faltaba y se
actualizan únicamente los campos editados y la numeración propuesta. Los campos
no editados, Pages y el contenido de las imágenes y otros miembros del ZIP se
conservan. El XML se vuelve a serializar y el ZIP se vuelve a empaquetar: su
representación binaria puede cambiar. Para CBR, se duplica el RAR y se actualiza
solo esa copia con RAR; se verifica su integridad antes de publicarla en la
carpeta de salida. No se convierte CBR a ZIP. Los originales solo se abren en lectura.

Cada exportación usa una carpeta nueva y archivos de creación exclusiva. Los
nombres repetidos dentro de un mismo origen se rechazan antes de exportar. Los errores de lectura bloquean
la exportación: retira esos archivos o corrígelos externamente y vuelve a cargarlos.
Si falla la escritura, se retira el archivo parcial de esa copia y se informa de
las copias ya completadas y su carpeta. La exportación se ejecuta en segundo
plano y hay que esperar a que termine antes de cerrar la aplicación.

## Solución de problemas: «File is not a zip file»

Si aparece «File is not a zip file» al añadir un `.cbz`, puede que el archivo
sea realmente un RAR con la extensión incorrecta. También puede ocurrir al
revés: un ZIP llamado `.cbr` puede producir un error de lectura de RAR.

1. Comprueba el formato real del archivo con 7-Zip o WinRAR.
2. Si el contenido es **RAR**, la extensión correcta es **`.cbr`**.
   Si el contenido es **ZIP**, la extensión correcta es **`.cbz`**.
3. Prueba a corregir manualmente la extensión sobre una copia del archivo.
   Asegúrate de que el Explorador muestra las extensiones para no terminar
   con un nombre como `comic.cbr.cbz`.
4. Retira la entrada con error de la lista y añade la copia con la extensión
   corregida.

**Cambiar la extensión no convierte el formato ni repara un archivo dañado.**
Si la extensión ya corresponde al formato real o el error continúa, comprueba
la integridad con 7-Zip o WinRAR: el archivo podría estar dañado o incompleto.

## Estructura y ampliaciones

```text
main.py                         Entrada de la aplicación
comic_metadata_editor/
    app.py                      Inicio de Qt
    models/comic.py             Datos de cada elemento
    services/collection.py      Lista y numeración en memoria
    ui/main_window.py           Ventana y controles
    ui/comic_table_model.py     Adaptación de los datos a la tabla Qt
    formats/cbz.py              Lectura de ComicInfo.xml dentro del CBZ
    formats/cbr.py              Lectura CBR y actualización de copias con RAR
    metadata/comic_info.py      Interpretación de campos XML
    services/common_fields.py  Comparación de metadatos
    services/export.py         Creación segura de copias con XML actualizado
    ui/export_worker.py        Exportación en segundo plano
```

Los modelos y servicios no dependen de Qt. La carga actual es síncrona:
las colecciones grandes pueden hacer que la ventana tarde en responder.
El XML admitido tiene un tamaño máximo de 2 MiB por archivo.

## Comprobar

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Las pruebas generan CBZ temporales y comprueban la lectura, campos comunes,
errores, selección y operaciones en memoria, además de verificar que los CBZ
conservan su contenido. También comprueban exportación, conservación de imágenes
y Pages, creación de XML, colisiones y fallos de escritura.
Qt se ejecuta sin mostrar ventanas durante las pruebas.
Las pruebas CBR crean archivos RAR sintéticos, verifican el arrastre mixto,
la lectura, la exportación, la conservación de imágenes y los hashes originales.
Se omiten si RAR/UnRAR no están instalados.

## Regenerar las capturas y el paquete portátil

Con el entorno del proyecto preparado, ejecuta `python -m tools.screenshots` en la raíz del código fuente para generar las capturas en ambos idiomas con datos ficticios y ajustes temporales.

Para compilar el lanzador, añade Zig 0.14.1 al PATH y ejecuta `python tools/windows/build.py` con Python y pip disponibles. El script descarga la distribución integrada de Python y los paquetes para Windows, comprueba sus hashes y crea el ZIP en `dist`. WinRAR se instala por separado.
