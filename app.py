# app.py - simple CLI loop
import winsound
from assistant import say, listen_once, parse_intent, run_intent

def beep():
    """Play a short beep sound (Windows only)."""
    winsound.Beep(1000, 300)  # (frequency in Hz, duration in ms)

def main():
    say("Mini voice OS ready. Say a command after the beep.")
    while True:
        say("Listening now. Speak a command.")
        beep()  # 🔔 Beep before mic starts
        text = listen_once()
        if not text:
            say("I didn't hear anything.")
            continue
        intent, slots = parse_intent(text)
        run_intent(intent, slots)

if __name__ == "__main__":
    main()
