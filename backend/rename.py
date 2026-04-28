import os
from mutagen.easyid3 import EasyID3
from mutagen.mp3 import MP3
import math

def count_digits(n):
    if n == 0:
        return 1
    return math.floor(math.log10(abs(n))) + 1


def renameFiles(FOLDER_PATH, INPUT_FILE):
    mp3_dateien = sorted([f for f in os.listdir(FOLDER_PATH) if f.lower().endswith(".mp3")])
    last_folder_in_path = os.path.basename(os.path.normpath(FOLDER_PATH))
    if INPUT_FILE is None:
        print("Keine Eingabedatei angegeben. ")
        neue_namen = [f"{last_folder_in_path} - {i+1:0{count_digits(len(mp3_dateien))}d}" for i in range(len(mp3_dateien))]
    else:
        with open(INPUT_FILE, "r", encoding="utf-8") as f:
            neue_namen = [zeile.strip() for zeile in f.readlines() if zeile.strip()]


    if len(neue_namen) != len(mp3_dateien):
        print(f"Fehler: {len(mp3_dateien)} MP3-Dateien aber {len(neue_namen)} Zeilen in der TXT-Datei.")
        exit(1)

    # --- Rename files and update tags ---
    for i, (alte_datei, neuer_name) in enumerate(zip(sorted(mp3_dateien), neue_namen), start=1):
        neuer_name_sicher = "".join(c for c in neuer_name if c.isalnum() or c in " _-").rstrip()
        if INPUT_FILE is None:
            neue_datei = f"{neuer_name_sicher}.mp3"
        else:
            neue_datei = f"{i-1:0{count_digits(len(mp3_dateien))}d} {neuer_name_sicher}.mp3"

        alter_pfad = os.path.join(FOLDER_PATH, alte_datei)
        neuer_pfad = os.path.join(FOLDER_PATH, neue_datei)

        os.rename(alter_pfad, neuer_pfad)

        # Set title and tracknumber with EasyID3
        try:
            audio = EasyID3(neuer_pfad)
        except Exception:
            audiofile = MP3(neuer_pfad)
            audiofile.add_tags()
            audiofile.save()
            audio = EasyID3(neuer_pfad)

        audio['title'] = neuer_name
        audio['tracknumber'] = f"{i:0{count_digits(len(mp3_dateien))}d}/{len(mp3_dateien):0{count_digits(len(mp3_dateien))}d}"
        audio.save()

        print(f"{alte_datei} → {neue_datei} | Tracknummer & Titel gesetzt.")

    print("Umbenennung und Metadaten-Update abgeschlossen.")

if __name__ == "__main__":
    INPUT_FILE = input("Gib den Pfad zur Textdatei ein: ").strip().strip("'")
    if not os.path.isfile(INPUT_FILE):
        if not (input(f"Die Datei '{INPUT_FILE}' existiert nicht. Möchtest du trozdem fortfahren? (j/n): ").strip().lower() == 'j'):
            raise FileNotFoundError(f"Die Datei '{INPUT_FILE}' existiert nicht.")
        else: 
            INPUT_FILE = None

    FOLDER_PATH = input("Gib den Pfad zum MP3-Ordner ein: ").strip().strip("'")
    if not os.path.isdir(FOLDER_PATH):
        raise NotADirectoryError(f"Der Ordner '{FOLDER_PATH}' existiert nicht.")
    renameFiles(FOLDER_PATH, INPUT_FILE)