import tkinter as tk
from tkinter import messagebox, filedialog, simpledialog, ttk
import queue
import sys
import os
import platform
import subprocess
# Ensure project root is on sys.path so `import backend.*` works when running from `frontend/`
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import threading
import backend.aax2mp3 as a2m

AAXpath = None
CHAPTERpath = None
ACTIVATIONbytes = None
console_queue = queue.Queue()

class ConsoleRedirect:
    def __init__(self, queue_obj):
        self.queue_obj = queue_obj

    def write(self, text):
        if text:
            self.queue_obj.put(text)

    def flush(self):
        pass

def choose_aax_file():
    global AAXpath
    AAXpath = filedialog.askopenfilename(title="Wähle deine AAX-Datei aus.", filetypes=[("AAX Dateien", "*.aax")])
    if AAXpath:
        result = a2m.check_imput_file(AAXpath)
        if not result[0]:
            messagebox.showerror("Fehler", result[1])
            AAXpath = None

def choose_chapter_file():
    global CHAPTERpath
    CHAPTERpath = filedialog.askopenfilename(title="Wähle deine Kapitel-Datei aus.", filetypes=[("Text Dateien", "*.txt")])

def get_activation_bytes():
    global ACTIVATIONbytes
    ACTIVATIONbytes = simpledialog.askstring("Eingabe", "Bitte Text eingeben:")
    if messagebox.askyesno("Frage", "Möchtest du die Activation bytes speichern?"):
        a2m.store_activation_bytes(ACTIVATIONbytes)

def ask_user():
    ok = messagebox.askyesno("Frage", "Möchtest du fortfahren?")
    print("Antwort:", ok)

def start_conversion():
    global AAXpath, CHAPTERpath, ACTIVATIONbytes
    FORCE_RENAME = False
    #INPUT_FILE, CHAPTER_FILE, ACTIVATION_BYTES, FOLDER_PATH, FORCE_RENAME
    if not AAXpath:
        messagebox.showerror("Fehler", "Bitte wähle eine AAX-Datei aus.")
        return
    if not ACTIVATIONbytes:
        messagebox.showerror("Fehler", "Bitte gib die Activation bytes ein.")
        return
    if not CHAPTERpath:
        FORCE_RENAME = messagebox.askyesno("Frage", "Möchtest du die Dateien basierend auf dem Buchtitle umbenennen?")
    
    # Starte Konvertierung in separatem Thread
    # Deaktiviere die Beenden-Schaltfläche solange die Konvertierung läuft
    global quit_button

    def _conversion_target():
        try:
            a2m.main(INPUT_FILE=AAXpath, CHAPTER_FILE=CHAPTERpath, ACTIVATION_BYTES=ACTIVATIONbytes, FORCE_RENAME=FORCE_RENAME)
            output_dir = os.path.dirname(AAXpath)
            if output_dir and os.path.exists(output_dir):
                if platform.system() == "Darwin":
                    subprocess.Popen(["open", output_dir])
                elif platform.system() == "Windows":
                    subprocess.Popen(["explorer", output_dir])
                elif platform.system() == "Linux":
                    subprocess.Popen(["xdg-open", output_dir])
        finally:
            try:
                quit_button.state(['!disabled'])
            except Exception:
                try:
                    quit_button.config(state=tk.NORMAL)
                except Exception:
                    pass

    try:
        quit_button.state(['disabled'])
    except Exception:
        try:
            quit_button.config(state=tk.DISABLED)
        except Exception:
            pass

    thread = threading.Thread(target=_conversion_target)
    thread.start()

root = tk.Tk()
root.title("aax2mp3 Converter")
root.geometry("600x850")
root.minsize(570, 650)
root.resizable(True, True)

# Color scheme
BG_COLOR = "#353535"
BUTTON_COLOR = "#3733B9"
TEXT_COLOR = "#FFFFFF"
LABEL_COLOR = "#666666"

root.configure(bg=BG_COLOR)

style = ttk.Style(root)
style.theme_use("clam")
style.configure(
    "Action.TButton",
    font=("Arial", 10),
    padding=(18, 8),
    borderwidth=0,
    relief="flat",
    background=BUTTON_COLOR,
    foreground="white",
)
style.map(
    "Action.TButton",
    background=[("active", BUTTON_COLOR), ("pressed", BUTTON_COLOR)],
    foreground=[("active", "white"), ("pressed", "white")],
)
style.configure(
    "Start.TButton",
    font=("Arial", 12, "bold"),
    padding=(24, 10),
    borderwidth=0,
    relief="flat",
    background="#34C759",
    foreground="white",
)
style.map(
    "Start.TButton",
    background=[("active", "#34C759"), ("pressed", "#34C759")],
    foreground=[("active", "white"), ("pressed", "white")],
)
style.configure(
    "Danger.TButton",
    font=("Arial", 12),
    padding=(24, 10),
    borderwidth=0,
    relief="flat",
    background="#FF3B30",
    foreground="white",
)
style.map(
    "Danger.TButton",
    background=[("active", "#FF3B30"), ("pressed", "#FF3B30")],
    foreground=[("active", "white"), ("pressed", "white")],
)

# Title
title_frame = tk.Frame(root, bg=BG_COLOR)
title_frame.pack(fill=tk.X, padx=20, pady=(20, 10))
title_label = tk.Label(title_frame, text="aax2mp3 Converter", font=("Arial", 24, "bold"), bg=BG_COLOR, fg=TEXT_COLOR)
title_label.pack(anchor="w")
subtitle_label = tk.Label(title_frame, text="Konvertiere AAX-Dateien zu MP3", font=("Arial", 11), bg=BG_COLOR, fg=LABEL_COLOR)
subtitle_label.pack(anchor="w")

# Main content frame
content_frame = tk.Frame(root, bg=BG_COLOR)
content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

# AAX File section
aax_frame = tk.LabelFrame(content_frame, text="1. AAX-Datei auswählen", font=("Arial", 11, "bold"), bg=BG_COLOR, fg=TEXT_COLOR, padx=15, pady=10)
aax_frame.pack(fill=tk.X, pady=10)
aax_label = tk.Label(aax_frame, text="Keine Datei gewählt", font=("Arial", 9), bg=BG_COLOR, fg=LABEL_COLOR, wraplength=400, justify=tk.LEFT)
aax_label.pack(anchor="w", pady=(0, 8))
aax_button = ttk.Button(aax_frame, text="AAX-Datei auswählen", command=lambda: choose_and_display_aax(), style="Action.TButton", cursor="coffee_mug")
aax_button.pack(anchor="w")

# Chapter File section
chap_frame = tk.LabelFrame(content_frame, text="2. Kapitel-Datei (optional)", font=("Arial", 11, "bold"), bg=BG_COLOR, fg=TEXT_COLOR, padx=15, pady=10)
chap_frame.pack(fill=tk.X, pady=10)
chap_label = tk.Label(chap_frame, text="Keine Datei gewählt", font=("Arial", 9), bg=BG_COLOR, fg=LABEL_COLOR, wraplength=400, justify=tk.LEFT)
chap_label.pack(anchor="w", pady=(0, 8))
chap_button = ttk.Button(chap_frame, text="Kapitel-Datei auswählen", command=lambda: choose_and_display_chap(), style="Action.TButton", cursor="coffee_mug")
chap_button.pack(anchor="w")

# Activation Bytes section
act_frame = tk.LabelFrame(content_frame, text="3. Activation Bytes", font=("Arial", 11, "bold"), bg=BG_COLOR, fg=TEXT_COLOR, padx=15, pady=10)
act_frame.pack(fill=tk.X, pady=10)
act_label = tk.Label(act_frame, text="Nicht eingegeben", font=("Arial", 9), bg=BG_COLOR, fg=LABEL_COLOR)
act_label.pack(anchor="w", pady=(0, 8))
act_button = ttk.Button(act_frame, text="Activation Bytes eingeben", command=lambda: get_and_display_act(), style="Action.TButton", cursor="coffee_mug")
act_button.pack(anchor="w")

# Button frame
button_frame = tk.Frame(root, bg=BG_COLOR)
button_frame.pack(fill=tk.X, padx=20, pady=(10, 20))

convert_button = ttk.Button(button_frame, text="▶ Konvertierung starten", command=start_conversion, style="Start.TButton", cursor="coffee_mug")
convert_button.pack(side=tk.LEFT, padx=(0, 10))

quit_button = ttk.Button(button_frame, text="Beenden", command=root.quit, style="Danger.TButton", cursor="coffee_mug")
quit_button.pack(side=tk.LEFT)

# Console output
console_frame = tk.LabelFrame(content_frame, text="Konsole", font=("Arial", 11, "bold"), bg=BG_COLOR, fg=TEXT_COLOR, padx=15, pady=10)
console_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))

console_text = tk.Text(
    console_frame,
    height=8,
    wrap=tk.WORD,
    bg="#222222",
    fg="#EAEAEA",
    insertbackground="#EAEAEA",
    relief=tk.FLAT,
    borderwidth=0,
    highlightthickness=0,
    font=("Menlo", 10),
    state=tk.DISABLED,
)
console_scrollbar = ttk.Scrollbar(console_frame, orient=tk.VERTICAL, command=console_text.yview)
console_text.configure(yscrollcommand=console_scrollbar.set)
console_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
console_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)


def poll_console():
    while not console_queue.empty():
        try:
            text = console_queue.get_nowait()
        except queue.Empty:
            break
        console_text.config(state=tk.NORMAL)
        console_text.insert(tk.END, text)
        console_text.see(tk.END)
        console_text.config(state=tk.DISABLED)
    root.after(50, poll_console)


sys.stdout = ConsoleRedirect(console_queue)
sys.stderr = ConsoleRedirect(console_queue)

# Update display functions
def choose_and_display_aax():
    global AAXpath
    choose_aax_file()
    if AAXpath:
        aax_label.config(text=f"✓ {AAXpath.split('/')[-1]}", fg="#34C759")
    else:
        aax_label.config(text="Keine Datei gewählt", fg=LABEL_COLOR)

def choose_and_display_chap():
    global CHAPTERpath
    choose_chapter_file()
    if CHAPTERpath:
        chap_label.config(text=f"✓ {CHAPTERpath.split('/')[-1]}", fg="#34C759")
    else:
        chap_label.config(text="Keine Datei gewählt", fg=LABEL_COLOR)

def get_and_display_act():
    global ACTIVATIONbytes
    get_activation_bytes()
    display_act()

def display_act():
    global ACTIVATIONbytes
    if ACTIVATIONbytes:
        act_label.config(text=f"✓ Activation Bytes eingegeben", fg="#34C759")
    else:
        act_label.config(text="Nicht eingegeben", fg=LABEL_COLOR)

ACTIVATIONbytes = a2m.get_stored_activation_bytes()
if ACTIVATIONbytes: display_act()

poll_console()
root.mainloop()
