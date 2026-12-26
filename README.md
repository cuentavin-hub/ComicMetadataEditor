# Comic Metadata Editor

[Español](README.es.md) · **English** · Windows x64 · English and Spanish

Edit the `ComicInfo.xml` inside a batch of CBZ and CBR comics. Compare the tags in a whole series, fix a few exceptions and export new copies without changing your originals.

I built this small desktop app with help from AI while organising my Kavita library. I wanted to see why an annual had ended up in a separate series. ComicTagger is useful for identifying issues and fetching metadata online. This editor focuses on the next step, when you already know which issues belong together and want to adjust their tags side by side. It works offline and needs no API key.

## Start on Windows

- **Portable ZIP** — If you have `ComicMetadataEditor-Windows-x64-ES-EN.zip`, extract the entire archive and open `ComicMetadataEditor.exe`. Keep the `_runtime` folder next to it. Python and the Qt libraries are included.
- **Source ZIP** — GitHub’s **Code → Download ZIP** contains Python source. See [Run from source](#run-from-source).
- **CBR support** — Install [WinRAR](https://www.rarlab.com/download.htm) separately. The app looks for `UnRAR.exe` and `Rar.exe` in the usual WinRAR folders and on PATH. CBZ works without WinRAR.

**Switch to English** using the **Idioma** dropdown at the top right. Spanish is the default on first launch. The app remembers your choice. Switching languages keeps your selection, proposed numbers and pending edits intact. It leaves comic metadata in its original language.

## Fix a series with annuals

Suppose twelve issues and two annuals belong to *El faro*. One annual has `El faro Annual` in its series tag. Here is how to prepare the files for a **Comic (Flexible)** library.

1. Drag the files onto the table. Use **Add folder** to load the comics directly inside one folder. Subfolders are skipped.
2. Select all fourteen rows. In **Common fields**, double-click **Value** for `Series` and enter `El faro`. Fields with differing or missing values show **Mixed or missing values**.
3. Select just the two annuals and set `Format` to `Annual`. If their own issue numbers are correct, leave `Number` alone. To fix just one number, select one row and edit its `Number` value.
4. Choose an existing output folder with **Browse…**. Use **Export copies of all files** to export every row. Check the copies outside the folder watched by Kavita before importing them.

![Only two annuals are selected. Format is set to Annual while the other twelve issues stay unchanged.](docs/images/en-annuals.png)

**Selection controls field edits. Numbering and export always affect the entire list.** If nothing is selected, field edits apply to all rows too.

## Number a run of issues

Load only the issues that share one sequence. Files load in natural order (1, 2, 10). Move selected rows with **Move up** and **Move down**. Once you move rows, new files go to the end of the list. **Clear list** clears the list and restores automatic sorting.

Set **Starting number** and **Step**, then click **Number all files**. Compare **Proposed number** with the original **Number**. Moving a row keeps its proposed number. Click **Number all files** again to recalculate after reordering. This will replace manual number corrections.

![Twelve unnumbered CBZ files with proposed issue numbers 1 through 12.](docs/images/en-numbering.png)

## Review and export

| Control | Effect |
| --- | --- |
| Add files | Pick one or more files. Duplicate paths are skipped. |
| Remove / Clear list | Remove selected rows or clear the list. Files stay on disk. |
| Clear selected field | Clear a field in the copies. |
| Discard all changes | Drop all pending edits and proposed numbers. |
| Auto-fit columns | Switch off to drag column borders manually. |
| Output folder | Choose a destination. The app remembers it between sessions. |

Edits remain in memory until export. Closing the window discards pending changes. Wait for export to finish before closing.

- Each source folder gets a new output folder. If `El faro` already exists, the app creates `El faro (2)` and keeps the original filenames and archive formats.
- Each copy gets one root-level `ComicInfo.xml`. The app creates missing XML, updates edited fields and proposed numbers, and preserves untouched metadata, page information and image contents. Repacking the archive may change its binary representation.
- For CBR, the app updates a temporary copy with RAR and checks its integrity before placing it in the output folder. Password-protected and multi-volume CBR files are unsupported.
- Read errors block export. Remove affected rows or fix and reload those files. If a write fails, the app reports the copies already completed.

## Troubleshooting

**“File is not a zip file”** — Check the actual archive type with 7-Zip or WinRAR. A ZIP comic uses `.cbz`, a RAR comic uses `.cbr`. Correct a mismatched extension on a copy, then reload it. Renaming cannot repair or convert an archive.

**Missing or ambiguous XML** — The reader prefers a root-level file. If there is none, it accepts a single nested `ComicInfo.xml`. Multiple equally valid candidates cause an error. XML files larger than 2 MiB are rejected. Large collections may take a while to load.

## Run from source

Install Python 3.13 for Windows. Open PowerShell in the extracted source directory and run the following commands. You can skip the first two if you already have the project environment set up.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

## Development

The Qt interface is in `comic_metadata_editor/ui`. Archive readers live in `formats`, XML handling in `metadata`, and list management, tag comparison and export in `services`.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m tools.screenshots
```

Tests use temporary comics. CBR tests skip automatically when RAR and UnRAR are unavailable. Screenshots use fictional metadata and temporary settings.

To rebuild the portable ZIP, put Zig 0.14.1 on PATH and run `python tools/windows/build.py` from the source directory with Python and pip available. The script downloads the embeddable Python runtime and Windows wheels, checks their hashes and builds the GUI launcher. The ZIP is written to `dist`. WinRAR is never bundled.
