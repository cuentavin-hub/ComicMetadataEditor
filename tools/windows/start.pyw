"""Start the editor with the packaged Qt plugins and report startup errors."""
import os
from pathlib import Path
import traceback

try:
    plugins = Path(__file__).resolve().parent / "Lib" / "site-packages" / "PySide6" / "plugins"
    os.environ["QT_PLUGIN_PATH"] = str(plugins)
    os.environ["QT_QPA_PLATFORM_PLUGIN_PATH"] = str(plugins / "platforms")
    from comic_metadata_editor.app import main
    raise SystemExit(main())
except Exception:
    import ctypes
    ctypes.windll.user32.MessageBoxW(None, traceback.format_exc(), "Comic Metadata Editor", 0x10)
    raise SystemExit(1)
