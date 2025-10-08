
# gui.py - very small Tkinter UI with a mic button
import threading
import tkinter as tk
from assistant import say, listen_once, parse_intent, run_intent


def listen_and_process(text_widget, status_label):
    status_label.config(text="Listening...")
    text = listen_once()
    if not text:
        status_label.config(text="No input")
        return
    text_widget.insert(tk.END, "You: " + text + "\n")
    intent, slots = parse_intent(text)
    run_intent(intent, slots)
    status_label.config(text="Ready")


def on_mic_click(text_widget, status_label):
    threading.Thread(target=listen_and_process, args=(text_widget,status_label), daemon=True).start()


def build_ui():
    root = tk.Tk()
    root.title("MiniVoiceOS")
    root.geometry("500x400")

    status = tk.Label(root, text="Ready")
    status.pack(pady=6)

    txt = tk.Text(root, height=15)
    txt.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)

    mic_btn = tk.Button(root, text="🎙️ Speak", command=lambda: on_mic_click(txt, status))
    mic_btn.pack(pady=10)

    root.mainloop()

if __name__ == "__main__":
    build_ui()

