
### `assistant.py`  (core functions)


# assistant.py - core functions for MiniVoiceOS (very simple, beginner friendly)
import os, sys, subprocess, datetime
from pathlib import Path
import psutil
import pyttsx3
import speech_recognition as sr
import webbrowser

# Create folders for notes
BASE_DIR = Path(__file__).parent
NOTES_DIR = BASE_DIR / "data" / "notes"
NOTES_DIR.mkdir(parents=True, exist_ok=True)

# Text-to-speech
engine = pyttsx3.init()
engine.setProperty('rate', 150)

def say(text):
    """Speak the given text and print it."""
    print("Assistant:", text)
    engine.say(text)
    engine.runAndWait()


def listen_once(timeout=5, phrase_time_limit=6):
    """Listen once from the default microphone using Google Web Speech (internet required).
    Returns lowercase text or empty string if nothing heard."""
    r = sr.Recognizer()
    with sr.Microphone() as source:
        r.adjust_for_ambient_noise(source, duration=0.5)
        print("Listening...")
        try:
            audio = r.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
        except Exception as e:
            print("Microphone listen error:", e)
            return ""
    try:
        text = r.recognize_google(audio)
        print("You said:", text)
        return text.lower()
    except sr.UnknownValueError:
        return ""
    except sr.RequestError:
        say("Speech service error – check your internet.")
        return ""


def parse_intent(cmd):
    """Very small rule-based intent parser.
    Returns (intent_name, slots)
    """
    cmd = (cmd or "").strip().lower()
    if not cmd:
        return ("none", {})
    if cmd.startswith("open ") or cmd.startswith("launch "):
        target = cmd.split(" ",1)[1]
        if "http" in target or "." in target:
            return ("open_url", {"url": target})
        return ("open_app", {"app": target})
    if cmd.startswith("create folder") or cmd.startswith("make folder"):
        parts = cmd.split(" ",2)
        name = parts[2] if len(parts) > 2 else "new_folder"
        return ("make_dir", {"name": name})
    if cmd.startswith("delete folder") or cmd.startswith("remove folder"):
        parts = cmd.split(" ",2)
        name = parts[2] if len(parts) > 2 else None
        return ("delete_path", {"name": name})
    if cmd.startswith("note ") or cmd.startswith("remember "):
        text = cmd.split(" ",1)[1]
        return ("take_note", {"text": text})
    if "read notes" in cmd or "read note" in cmd:
        return ("read_notes", {})
    if "cpu" in cmd and "usage" in cmd:
        return ("cpu_usage", {})
    if "memory" in cmd or "ram" in cmd:
        return ("memory_usage", {})
    if "time" in cmd:
        return ("time_now", {})
    if cmd in ("exit","quit","stop"):
        return ("exit", {})
    return ("unknown", {"raw": cmd})


def run_intent(intent, slots):
    """Execute the simple actions for each intent."""
    try:
        if intent == "open_url":
            url = slots.get("url", "")
            if not url.startswith("http"):
                url = "http://" + url
            webbrowser.open(url)
            say(f"Opening {url}")
        elif intent == "open_app":
            app = slots.get("app","")
            if "chrome" in app or "browser" in app:
                webbrowser.open("https://www.google.com")
                say("Opening browser")
                return
            try:
                if os.name == "nt":
                    subprocess.Popen(app, shell=True)
                else:
                    subprocess.Popen([app])
                say(f"Opening {app}")
            except Exception:
                say("Cannot open that application.")
        elif intent == "make_dir":
            name = slots.get("name","new_folder")
            p = Path(name).expanduser()
            p.mkdir(parents=True, exist_ok=True)
            say(f"Folder {p} created.")
        elif intent == "delete_path":
            name = slots.get("name")
            if not name:
                say("Please say the folder name to delete.")
                return
            p = Path(name).expanduser()
            if not p.exists():
                say("Folder not found.")
                return
            trash = p.parent / (p.name + ".trash")
            p.rename(trash)
            say(f"Moved {p.name} to trash.")
        elif intent == "take_note":
            text = slots.get("text","")
            ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            (NOTES_DIR / f"note_{ts}.txt").write_text(text, encoding="utf-8")
            say("Note saved.")
        elif intent == "read_notes":
            files = sorted(NOTES_DIR.glob("note_*.txt"))
            if not files:
                say("No notes yet.")
                return
            last = files[-1].read_text(encoding="utf-8")
            say("Last note: " + last)
        elif intent == "cpu_usage":
            say(f"CPU usage is {psutil.cpu_percent(interval=0.5)} percent.")
        elif intent == "memory_usage":
            say(f"Memory used {int(psutil.virtual_memory().percent)} percent.")
        elif intent == "time_now":
            say(datetime.datetime.now().strftime("It is %I:%M %p"))
        elif intent == "exit":
            say("Goodbye.")
            sys.exit(0)
        else:
            say("Sorry, I didn't understand.")
    except Exception as e:
        say("Error: " + str(e))


