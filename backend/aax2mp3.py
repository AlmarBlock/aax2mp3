import json
import subprocess
import os
import time
from .rename import renameFiles
from .spreadImg import spreadImage
from .utility import get_app_dir

def println():
    print("")

def main(INPUT_FILE, CHAPTER_FILE, ACTIVATION_BYTES, FORCE_RENAME):
    start_time = time.time()
    
    FOLDER_PATH = os.path.dirname(INPUT_FILE)
    if not FOLDER_PATH:
        raise ValueError("Der Pfad zur Audiodatei ist ungültig.")
    
    AAX_FILE = INPUT_FILE
    INPUT_FILE = INPUT_FILE.replace(".aax", ".m4b")

    print(f"Konvertiere '{AAX_FILE}' → '{INPUT_FILE}'")
    # Converting AAX to M4B
    cmd = [
        "ffmpeg", "-y", "-activation_bytes", ACTIVATION_BYTES, "-i", f"{AAX_FILE}", "-codec", "copy", f"{INPUT_FILE}"
    ]
    if os.path.exists("/opt/homebrew/bin/ffmpeg"):
        cmd[0] = "/opt/homebrew/bin/ffmpeg"
    subprocess.run(cmd, check=True)

    print(f"Extrahieren des Titels...")
    cmd = ["ffprobe", "-v", "quiet", "-show_entries", "format_tags=title", "-of", "default=noprint_wrappers=1:nokey=1", f"{INPUT_FILE}"]
    if os.path.exists("/opt/homebrew/bin/ffprobe"):
        cmd[0] = "/opt/homebrew/bin/ffprobe"
    TITLE = subprocess.run(cmd, stdout=subprocess.PIPE, text=True)
    print(f"Gefundener Titel: '{TITLE.stdout.strip()}'")
    OUTPUT_DIR = f"{FOLDER_PATH}/{TITLE.stdout.strip()}"
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    data = extract_chapters(INPUT_FILE)

    print(f"Konvertiere '{INPUT_FILE}' → MP3-Dateien...")
    for i, chap in enumerate(data["chapters"]):
        start = chap["start_time"]
        end = chap["end_time"]
        title = chap.get("tags", {}).get("title", f"Kapitel_{i}")
        # Reduziere die Kapitelzahl um 1 bei "Chapter X" Format
        if title.startswith("Chapter "):
            try:
                chapter_num = int(title.replace("Chapter ", ""))
                title = f"Chapter {chapter_num - 1}"
            except ValueError:
                pass  # Falls die Konvertierung fehlschlägt, behalte den ursprünglichen Titel
        # Ersetze ungültige Dateinamen-Zeichen
        safe_title = "".join(c if c.isalnum() or c in " _-" else "_" for c in title)
        output_mp3 = os.path.join(OUTPUT_DIR, f"{i:03d}_{safe_title}.mp3")
        cmd = [
            "ffmpeg", "-hide_banner", "-loglevel", "error",
            "-i", INPUT_FILE,
            "-ss", str(start), "-to", str(end),
            "-acodec", "libmp3lame", "-ab", "128k",
            output_mp3
        ]
        if os.path.exists("/opt/homebrew/bin/ffmpeg"):
            cmd[0] = "/opt/homebrew/bin/ffmpeg"
        subprocess.run(cmd, check=True)
        print(f"{output_mp3} | erstellt.")

    print(f"Alle Kapitel wurden in '{OUTPUT_DIR}' gespeichert.")
    if CHAPTER_FILE:
        print(f"Umbenenen der Dateien basierend auf '{CHAPTER_FILE}'...")
        renameFiles(OUTPUT_DIR, CHAPTER_FILE)
    if FORCE_RENAME:
        renameFiles(OUTPUT_DIR, CHAPTER_FILE)
    print("Verbreiten des Covers auf alle MP3-Dateien...")
    spreadImage(OUTPUT_DIR)
    minutes, seconds = divmod((time.time() - start_time), 60)
    print(f"Konvertierung wurde in {int(minutes)} Minuten und {seconds:.2f} Sekunden abgeschlossen.")

def check_imput_file(INPUT_FILE):
    if not os.path.isfile(INPUT_FILE):
        errorMessage = f"Die Datei '{INPUT_FILE}' existiert nicht."
        return [False, errorMessage]
    else: 
        if not INPUT_FILE.lower().endswith(".aax"):
            errorMessage = f"Die Datei '{INPUT_FILE}' ist keine AAX-Datei."
            return [False, errorMessage]
        return [True, ""]
    
def extract_chapters(INPUT_FILE):
    print(f"Extrahieren der Kapitel...")
    cmd = ["ffprobe", "-i", f"{INPUT_FILE}", "-print_format", "json", "-show_chapters"]
    if os.path.exists("/opt/homebrew/bin/ffprobe"):
        cmd[0] = "/opt/homebrew/bin/ffprobe"
    CHAP_JSON = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    data = json.loads(CHAP_JSON.stdout)
    print(f"Kapitel extrahiert: {len(data['chapters'])} Kapitel gefunden.")
    return data

def check_chapter_file(CHAPTER_FILE, data):
    if not os.path.isfile(CHAPTER_FILE):
        errorMessage = f"Die Datei '{CHAPTER_FILE}' existiert nicht."
        return [False, errorMessage]
    else:
        with open(CHAPTER_FILE, "r", encoding="utf-8") as f:
            lines = [line.strip() for line in f.readlines() if line.strip()]
        if len(lines) != len(data["chapters"]):
            errorMessage = f"Die Anzahl der Zeilen in '{CHAPTER_FILE}' ({len(lines)}) stimmt nicht mit der Anzahl der Kapitel ({len(data['chapters'])}) überein."
            return [False, errorMessage]
        return [True, ""]
    
def get_stored_activation_bytes():
    APP_DIR = get_app_dir()
    APP_DIR.mkdir(exist_ok=True)
    DOTENV_FILE = APP_DIR / ".env"

    if DOTENV_FILE.is_file():
        with open(DOTENV_FILE, "r", encoding="utf-8") as f:
            for line in f:
                if line.startswith("ACTIVATION_BYTES="):
                    return line.strip().split("=", 1)[1]
    return None

def store_activation_bytes(ACTIVATION_BYTES):
    APP_DIR = get_app_dir()
    APP_DIR.mkdir(exist_ok=True)
    DOTENV_FILE = APP_DIR / ".env"
    with open(DOTENV_FILE, "w", encoding="utf-8") as f:
        f.write(f"ACTIVATION_BYTES={ACTIVATION_BYTES}\n")

if __name__ == "__main__":
    ## SECTION - Activation bytes
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    DOTENV_FILE = os.path.join(BASE_DIR, ".env")

    if not get_stored_activation_bytes():
        print(f"Es wurden keine Activation bytes in der '{DOTENV_FILE}' Datei gefunden. Diese werden benötigt, um AAX-Dateien zu konvertieren.")
        print(f"Bitte gehe zu https://audible-tools.kamsker.at, um die Activation bytes zu erhalten. (Im erweiterten Modus kannst du die Activation bytes ablesen.)")
        ACTIVATION_BYTES = input("Bitte gib die Activation bytes ein: ").strip()
        if ACTIVATION_BYTES == "" or ACTIVATION_BYTES is None:
            println()
            print("Aktivierungsbytes sind erforderlich, um AAX-Dateien zu konvertieren.")
            print("Zu bekommen unter: https://audible-tools.kamsker.at")
            exit(0)
        SAVE_ACTIVATION = input("Möchtest du die Activation bytes in der .env Datei speichern? (J/n): ").strip().lower()
        if not SAVE_ACTIVATION or SAVE_ACTIVATION == 'j':
            with open(DOTENV_FILE, "w") as f:
                f.write(f"ACTIVATION_BYTES={ACTIVATION_BYTES}\n")
    ## !SECTION - Activation bytes

    ## SECTION - Input file
    INPUT_FILE = input("Gib den Pfad zur Audiodatei ein: ").strip().strip("'")
    if not (check_imput_file(INPUT_FILE)[0]): print(check_imput_file(INPUT_FILE)[1]); exit(0)
    ## !SECTION - Input file

    data = extract_chapters(INPUT_FILE)

    CHAPTER_FILE_ACCETED = False
    while not CHAPTER_FILE_ACCETED:
        CHAPTER_FILE = input("Gib den Pfad zur Kapitel-Datei ein: ").strip().strip("'")
        if os.path.isfile(CHAPTER_FILE):
            chapter_check_response = check_chapter_file(CHAPTER_FILE, data)
            if not chapter_check_response[0]:
                print(chapter_check_response[1])
                inp = input("Möchtest du eine neue Datei angeben? (J/n): ").strip().lower()
                if not inp or inp == 'j':
                    continue
                else:
                    inp = input("Möchtest du sie trozdem umbennen? (J/n): ").strip().lower()
                    if not inp or inp == 'j':
                        FORCE_RENAME = True
                    else:
                        FORCE_RENAME = False
                        print(f"Datein werden nicht umbenannt.")
                        println()
                    CHAPTER_FILE_ACCETED = True
            else:
                FORCE_RENAME = False
                CHAPTER_FILE_ACCETED = True
        else:
            inp = input("Möchtest du sie trozdem umbennen? (J/n): ").strip().lower()
            if not inp or inp == 'j':
                FORCE_RENAME = True
            else:
                FORCE_RENAME = False
                print(f"Datein werden nicht umbenannt.")
                println()
            CHAPTER_FILE_ACCETED = True
            CHAPTER_FILE = None

    main(INPUT_FILE, CHAPTER_FILE, ACTIVATION_BYTES, FORCE_RENAME)