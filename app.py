#!/usr/bin/env python3
"""tally - counts words, characters, sentences and reading time for pasted text."""
import json
import os
import re
import sys
import tkinter as tk
from tkinter import ttk

NAME = "tally"
WORD_RE = re.compile(r"[^\W_]+(?:['’\-][^\W_]+)*", re.UNICODE)
SENTENCE_RE = re.compile(r"[^.!?…]+[.!?…]+|[^.!?…]+$")


def config_dir():
    if sys.platform.startswith("win"):
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
    else:
        base = os.path.join(os.path.expanduser("~"), ".config")
    path = os.path.join(base, NAME)
    os.makedirs(path, exist_ok=True)
    return path


def analyse(text, wpm=230):
    words = WORD_RE.findall(text)
    sentences = [s for s in SENTENCE_RE.findall(text) if re.search(r"\w", s)]
    paragraphs = [p for p in re.split(r"\n\s*\n", text) if p.strip()]
    wpm = max(50, min(1000, wpm))
    minutes = len(words) / float(wpm)
    return {
        "words": len(words),
        "chars": len(text),
        "chars_nospace": len(re.sub(r"\s", "", text)),
        "sentences": len(sentences),
        "paragraphs": len(paragraphs),
        "unique": len(set(w.lower() for w in words)),
        "avg_word": (sum(len(w) for w in words) / len(words)) if words else 0.0,
        "minutes": minutes,
        "top": top_words(words),
    }


def top_words(words, n=5):
    stop = {"the", "a", "an", "and", "or", "of", "to", "in", "is", "it", "that", "for", "on", "as", "with", "was"}
    counts = {}
    for w in words:
        w = w.lower()
        if len(w) > 2 and w not in stop:
            counts[w] = counts.get(w, 0) + 1
    return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:n]


def reading_time(minutes):
    if minutes <= 0:
        return "0 sec"
    secs = int(round(minutes * 60))
    if secs < 60:
        return "%d sec" % max(1, secs)
    m, s = divmod(secs, 60)
    return "%d min %02d sec" % (m, s)


class Tally:
    FIELDS = [("words", "Words"), ("chars", "Characters"), ("chars_nospace", "Characters (no spaces)"),
              ("sentences", "Sentences"), ("paragraphs", "Paragraphs"), ("unique", "Unique words"),
              ("avg_word", "Average word length"), ("read", "Reading time"), ("top", "Most used")]

    def __init__(self, root):
        self.root = root
        root.title("tally")
        root.geometry("760x420")
        root.minsize(560, 320)
        root.protocol("WM_DELETE_WINDOW", self.quit)
        prefs = self.load()

        left = tk.Frame(root)
        left.pack(side="left", fill="both", expand=True, padx=(10, 4), pady=10)
        self.text = tk.Text(left, wrap="word", undo=True, font=("Helvetica", 13))
        sb = tk.Scrollbar(left, command=self.text.yview)
        self.text.config(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.text.pack(fill="both", expand=True)
        self.text.bind("<<Modified>>", self.on_change)

        right = tk.Frame(root)
        right.pack(side="right", fill="y", padx=(4, 10), pady=10)
        self.vars = {}
        for key, label in self.FIELDS:
            tk.Label(right, text=label, anchor="w", fg="#555").pack(fill="x")
            var = tk.StringVar(value="0")
            tk.Label(right, textvariable=var, anchor="w", font=("Helvetica", 13, "bold"),
                     wraplength=200, justify="left").pack(fill="x", pady=(0, 4))
            self.vars[key] = var
        row = tk.Frame(right)
        row.pack(fill="x", pady=4)
        tk.Label(row, text="Words/min").pack(side="left")
        self.wpm = tk.StringVar(value=str(prefs.get("wpm", 230)))
        sp = tk.Spinbox(row, from_=50, to=1000, increment=10, width=6, textvariable=self.wpm,
                        command=self.update)
        sp.pack(side="left", padx=4)
        sp.bind("<KeyRelease>", lambda e: self.update())
        tk.Button(right, text="Paste (Ctrl+Shift+V)", command=self.paste_replace).pack(fill="x", pady=2)
        tk.Button(right, text="Copy summary (Ctrl+Shift+C)", command=self.copy_summary).pack(fill="x", pady=2)
        tk.Button(right, text="Clear (Ctrl+L)", command=self.clear).pack(fill="x", pady=2)

        root.bind("<Control-Shift-V>", lambda e: self.paste_replace())
        root.bind("<Control-Shift-C>", lambda e: self.copy_summary())
        root.bind("<Control-l>", lambda e: self.clear())
        root.bind("<Control-q>", lambda e: self.quit())
        self.text.focus_set()
        self.update()

    def get_wpm(self):
        try:
            return int(float(self.wpm.get()))
        except ValueError:
            return 230

    def on_change(self, _e):
        if self.text.edit_modified():
            self.text.edit_modified(False)
            self.update()

    def update(self):
        r = analyse(self.text.get("1.0", "end-1c"), self.get_wpm())
        self.last = r
        for key in ("words", "chars", "chars_nospace", "sentences", "paragraphs", "unique"):
            self.vars[key].set("{:,}".format(r[key]))
        self.vars["avg_word"].set("%.1f" % r["avg_word"])
        self.vars["read"].set(reading_time(r["minutes"]))
        self.vars["top"].set(", ".join("%s (%d)" % kv for kv in r["top"]) or "-")

    def summary(self):
        r = self.last
        return ("Words: %d\nCharacters: %d (%d without spaces)\nSentences: %d\nParagraphs: %d\n"
                "Reading time: %s at %d wpm" % (r["words"], r["chars"], r["chars_nospace"], r["sentences"],
                                               r["paragraphs"], reading_time(r["minutes"]), self.get_wpm()))

    def paste_replace(self):
        try:
            clip = self.root.clipboard_get()
        except tk.TclError:
            return
        self.text.delete("1.0", "end")
        self.text.insert("1.0", clip)

    def copy_summary(self):
        self.root.clipboard_clear()
        self.root.clipboard_append(self.summary())

    def clear(self):
        self.text.delete("1.0", "end")

    def path(self):
        return os.path.join(config_dir(), "prefs.json")

    def load(self):
        try:
            with open(self.path(), "r", encoding="utf-8") as fh:
                data = json.load(fh)
            return data if isinstance(data, dict) else {}
        except (OSError, ValueError):
            return {}

    def quit(self):
        try:
            with open(self.path(), "w", encoding="utf-8") as fh:
                json.dump({"wpm": max(50, min(1000, self.get_wpm()))}, fh)
        except OSError:
            pass
        self.root.destroy()


def main(_autoclose_ms=None):
    root = tk.Tk()
    Tally(root)
    if _autoclose_ms:
        root.after(_autoclose_ms, root.destroy)
    root.mainloop()


if __name__ == "__main__":
    main()
