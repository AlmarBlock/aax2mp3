# AAX to MP3

## Voraussetzungen

### Activation Bytes
Es wird ein Activation Code benötigt. Dieser kann auf dieser [Webseite](https://audible-tools.kamsker.at) generiert werden.  

Alternativ ist dies auch lokal möglich, dafür kann [audible-activator](https://github.com/inAudible-NG/audible-activator) genutzt werden.

### Programme
Zur Konvertierung wird [ffmpeg](https://ffmpeg.org) (und `ffprobe`) verwendet und muss daher auf dem PC installiert sein.  
#### Windows
Um ffmpeg auf windows zu installerien kann wnget (vorinstalliertet package manager) verwendet werden, dafür einfach folgenden command in einem Terminal ausführen:
```bash
winget install ffmpeg
```

#### Überprüfung
Um zu überprüfen, ob `ffmpeg` installiert ist, kann folgender Befehl in einem Terminal eingegeben werden:

```bash
ffmpeg -version
```

### Python Extensions
Es werden die beiden Drittanbieter-Erweiterungen `mutagen` und `Pillow` verwendet; diese müssen manuell installiert werden.

```bash
pip install -r requirements.txt
```

## Benutzung
Öffne ein Terminal und gehe in den Ordner, in dem diese Dateien gespeichert sind.  
Starte dann das Hauptskript:

```bash
python3 aax2mp3.py
```

Alle anderen Scripte können auch eigenständig verwendet werden, falls dies gewünscht sein sollte.

## Optionen

### Activation Code
Beim ersten Start wird der Activation Code benötigt. Dieser kann dann im Ordner gespeichert werden.  
Wenn er nicht gespeichert werden soll, muss er jedes Mal erneut eingegeben werden.

### AAX-Datei
Die AAX-Datei kann aus deinem Audible-Konto heruntergeladen werden: [Bibliothek](https://www.audible.de/library/titles)

### Kapitel-Datei
Wenn die extrahierten Kapitel automatisch benannt werden sollen, muss eine einfache `.txt`-Datei mit den Namen aller Kapitel angegeben werden. Jeder Name muss dabei in eine neue Zeile geschrieben werden.

Ein guter Ort, um alle Kapitelnamen zu finden, ist [musicbrainz.org](https://musicbrainz.org).  
> Tipp: `Display credits at bottom` aktivieren.

```text
Kapitel Name 1
Kapitel Name 2
Kapitel Name 3
...
```

Wenn keine Kapitel-Datei angegeben wird, kann der Schritt entweder übersprungen werden; dann werden die Dateien nach dem Schema `XXX_Chapter XXX.mp3` benannt.  
Alternativ können sie in das Schema `<Hörbuch Name> XXX.mp3` umbenannt werden. Dafür einfach die Option `trotzdem umbenennen` auswählen.

## Output
Nach der Konvertierung sollte sich im selben Ordner wie die AAX-Datei ein neuer Ordner mit dem Namen des Hörbuchs befinden. Dieser enthält alle MP3-Dateien.

Ebenso wird dort ein cover.jpg sein, welches das Cover des Hörbuchs ist.

Es gibt ebeso noch eine `.m4b` Hörbuch Datei.

Alle nicht (mehr) gebrauchten Datein können problemlos gelöscht werden.
