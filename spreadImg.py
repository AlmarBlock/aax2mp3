from __future__ import annotations
from mutagen.id3 import ID3, APIC, ID3NoHeaderError
import io
import os
from typing import Optional, Tuple

def extract_image_from_first(mp3_paths: list[str]) -> Optional[Tuple[bytes, str]]:
	if not mp3_paths:
		print("Keine MP3-Dateien gefunden.")
		return None

	first = mp3_paths[0]
	try:
		tags = ID3(first)
	except ID3NoHeaderError:
		print(f"Keine ID3-Tags in {first}")
		return None

	apics = tags.getall('APIC')
	if not apics:
		print(f"Keine eingebettete Grafik in {first} gefunden.")
		return None

	apic = apics[0]
	data = apic.data
	mime = apic.mime or 'image/jpeg'
	return data, mime

def save_cover_image(data: bytes, mime: str, folder: str) -> str:
	# Default target path
	cover_jpg = os.path.join(folder, 'cover.jpg')

	if 'jpeg' in mime.lower() or 'jpg' in mime.lower():
		with open(cover_jpg, 'wb') as fh:
			fh.write(data)
		return cover_jpg

	# If PNG, try to convert to JPEG if Pillow available
	if 'png' in mime.lower():
		try:
			from PIL import Image

			img = Image.open(io.BytesIO(data)).convert('RGB')
			img.save(cover_jpg, format='JPEG', quality=95)
			return cover_jpg
		except Exception:
			# Pillow not available or conversion failed -> fall back
			fallback = os.path.join(folder, 'cover.png')
			with open(fallback, 'wb') as fh:
				fh.write(data)
			print("Hinweis: Eingebettetes Bild ist PNG. Pillow fehlt oder Konversion schlug fehl."
				  f" Datei wurde als {fallback} gespeichert.")
			return fallback

	# Unknown MIME: write raw bytes as JPG (best-effort)
	with open(cover_jpg, 'wb') as fh:
		fh.write(data)
	return cover_jpg

def copy_image_to_mp3s(data: bytes, mime: str, mp3_paths: list[str]) -> None:
	for path in mp3_paths:
		try:
			try:
				tags = ID3(path)
			except ID3NoHeaderError:
				tags = ID3()

			# remove existing APIC frames
			tags.delall('APIC')

			apic = APIC(
				encoding=3,
				mime=mime,
				type=3,
				desc='cover',
				data=data,
			)
			tags.add(apic)
			tags.save(path)
			print(f"Bild → {path} | Bild gesetzt.")
		except Exception as exc:
			print(f"Fehler beim Schreiben der Tags in {path}: {exc}")

def find_mp3s(folder: str) -> list[str]:
	files = [f for f in os.listdir(folder) if f.lower().endswith('.mp3')]
	files.sort()
	return [os.path.join(folder, f) for f in files]

def spreadImage(inp: str) -> int:
	folder = os.path.abspath(inp)
	mp3s = find_mp3s(folder)
	if not mp3s:
		print('Keine MP3-Dateien im Ordner gefunden.')
		return

	res = extract_image_from_first(mp3s)
	if not res:
		return
	data, mime = res

	cover_path = save_cover_image(data, mime, folder)
	print(f"Cover gespeichert als: {cover_path}")

	# copy to subsequent mp3s
	others = mp3s[1:]
	if not others:
		print('Keine weiteren MP3-Dateien zum Kopieren gefunden.')
		return

	copy_image_to_mp3s(data, mime, others)

if __name__ == '__main__':
	inp = input("Gib den Pfad zum MP3-Ordner ein (ENTER = aktuelles Verzeichnis): ").strip().strip("'")
	if not inp:
		inp = '.'
	spreadImage(inp)
