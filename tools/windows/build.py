"""Build the portable Windows x64 ZIP from the repository root using Python and Zig 0.14.1."""
from pathlib import Path
import hashlib
import shutil
import subprocess
import sys
import tempfile
from urllib.request import urlretrieve
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[2]
TOOLS = Path(__file__).resolve().parent
PYTHON_URL = "https://www.python.org/ftp/python/3.13.15/python-3.13.15-embed-amd64.zip"
HASHES = {
    "python.zip": "d1f04d990aee1253d8569e8e5104e30fa9f5fa830899f14843448872d936a2cf",
    "pyside6_essentials-6.11.2-cp310-abi3-win_amd64.whl": "c8a29def77032773a30879f7f24415b5395ad08592d147c170824ef4c735dfc1",
    "shiboken6-6.11.2-cp310-abi3-win_amd64.whl": "6ab0eba1c904455df621f9a6df3ca2bb896bab8670572d2bc4e37804ae91f19a",
    "rarfile-4.5-py3-none-any.whl": "c74341f4b9a3a3ebb35ef396d59daf059eb028f34995a7162950a41d97b84de9",
}


def install_runtime(runtime, cache):
    cache.mkdir(parents=True, exist_ok=True)
    if not (cache / "python.zip").is_file():
        urlretrieve(PYTHON_URL, cache / "python.zip")
    if any(not (cache / filename).is_file() for filename in HASHES if filename.endswith(".whl")):
        subprocess.run([sys.executable, "-m", "pip", "download", "--dest", str(cache),
                        "--only-binary=:all:", "--no-deps", "--platform", "win_amd64",
                        "--implementation", "cp", "--python-version", "3.13", "--abi", "cp313",
                        "PySide6-Essentials==6.11.2", "shiboken6==6.11.2", "rarfile==4.5"], check=True)
    site = runtime / "Lib" / "site-packages"
    for filename, digest in HASHES.items():
        path = cache / filename
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected SHA-256 for {filename}")
        with ZipFile(path) as archive:
            if filename == "python.zip":
                archive.extractall(runtime)
                continue
            for name in archive.namelist():
                if "__pycache__" in name:
                    continue
                if name.startswith("PySide6/"):
                    part = name.split("/", 1)[1]
                    if not (part in {"QtCore.pyd", "QtGui.pyd", "QtWidgets.pyd", "Qt6Core.dll",
                                    "Qt6Gui.dll", "Qt6Widgets.dll", "pyside6.abi3.dll",
                                    "plugins/platforms/qwindows.dll", "plugins/platforms/qoffscreen.dll",
                                    "plugins/styles/qmodernwindowsstyle.dll", "plugins/imageformats/qico.dll"}
                            or part.startswith(("msvcp", "vcruntime", "concrt"))
                            or (part.endswith(".py") and ("/" not in part or part.startswith("support/")))):
                        continue
                if name.startswith("shiboken6/") and not name.endswith((".dll", ".pyd", ".py")):
                    continue
                if ".dist-info/" in name:
                    if name.endswith("/licenses/LICENSE") and name.startswith("rarfile-"):
                        (runtime.parent / "licenses" / "rarfile-LICENSE.txt").write_bytes(archive.read(name))
                    continue
                archive.extract(name, site)
    (runtime / "python313._pth").write_text("python313.zip\n.\nLib\\site-packages\nimport site\n", encoding="ascii")
    shutil.copy2(TOOLS / "start.pyw", runtime)
    shutil.copytree(ROOT / "comic_metadata_editor", runtime / "comic_metadata_editor",
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))


def build():
    output = ROOT / "dist"
    output.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        app = Path(tmp) / "ComicMetadataEditor"
        shutil.copytree(TOOLS / "licenses", app / "licenses")
        install_runtime(app / "_runtime", ROOT / "build" / "cache")
        subprocess.run(["zig", "cc", "-target", "x86_64-windows-gnu", "-Os", "-s", "-municode",
                        "-Wl,--subsystem,windows", str(TOOLS / "launcher.c"), "-o",
                        str(app / "ComicMetadataEditor.exe"), "-luser32"], check=True)
        for name in ("README.md", "README.es.md"):
            shutil.copy2(ROOT / name, app)
        shutil.copytree(ROOT / "docs" / "images", app / "docs" / "images")
        shutil.copy2(TOOLS / "LEEME.txt", app)
        with ZipFile(output / "ComicMetadataEditor-Windows-x64-ES-EN.zip", "w", ZIP_DEFLATED) as z:
            for path in sorted(app.rglob("*")):
                if path.is_file() and path.suffix not in {".obj", ".pdb"}:
                    z.write(path, path.relative_to(tmp))


if __name__ == "__main__":
    build()
