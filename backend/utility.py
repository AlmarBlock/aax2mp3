import sys
from pathlib import Path
    
def get_app_dir():
    if getattr(sys, 'frozen', False):  # py2app / PyInstaller
        return Path.home() / "Documents" / ".aax2mp3"
    else:
        # im Dev‑Modus: dort, wo dein Projekt liegt
        return Path(__file__).parent