# AAX to MP3

## Vorraussetzungen
### Activation Bytes
Es wird ein activation code benötigt, dieser kann auf dieser [Websiete](https://audible-tools.kamsker.at) generiert werden. 

Es ist auch local möglich, nutzte dafür [audible-activator](https://github.com/inAudible-NG/audible-activator).

### Programme
Zur konvertierung wird [ffmpeg](https://ffmpeg.org) benutzt und muss daher auf dem PC installiert sein.

Um zu überpfüfen, ob ffmpeg installiert ist, kann folgedes in einem Terminal eingegeben werden.
```bash
ffmpeg -version
```

### Python Extentions
Es werden die beiden 3rd-Party erweterungen: mutagen & Pillow verwendet, diese müssen manuell installiert werden.
```bash
pip install -r requirements.txt
```

## Benutzung
Öffne ein Terminal und gehe zu dem Ordner, wo diese Datein gespeichert sind. 
Starte dann das haupt Script.
```bash
python3 aax2mp3.py
```

## Optionen
### Activation Code
Bei ersten starten wird der activation code benötigt, dieser kann dann im ordner gespeichert werden. -> Wenn er nicht gespeichert werden soll, muss man ihn jedesmal erneut eingeben.

### AAX Datei
Die AAX datei kann von deinem Audible account herruntergeladen werden. [Bibliothek](https://www.audible.de/library/titles)

### Kapitel-Datei
Wenn man die extrahierten Kapitel automatisch bennen lassen will, muss eine einfache `.txt` datei mit den namen zu allen Kapiteln angegeben werden. Jeder Name muss dabei in einer neues Zeile geschireben werden.
Ein guter ort um alle Namen der Kapitel zu bekommen ist [musicbrainz.org](https://musicbrainz.org).
> (Tipp: `Display credits at bottom` aktivieren.)
```
Kapitel Name 1
Kapitel Name 2
Kapitel Name 3
...
```

Wenn keien Kapitel Datei angegeben wird, kann der Schritt entweder ganz übersprungen werden, dann werden die Datein nach dem Schemata `XXX_Chapter XXX.mp3` bennant. Oder sie können in das Schemata `Kapitel XXX.mp3` umgewandet werden, dafür einfach die Option `trozdem umbennen` auswählen.

## Output
Nach der Konvertierung sollte, in selben ordner wie die AAX datei, ein neuer Ordner mit dem Namen des Hörbuch sein. Dieser enthällt alle mp3 Datein.