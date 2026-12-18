import os
import shutil
import subprocess
import tkinter as tk

from gestos import KEYS, Dictionary, nearest
from language import tr
from touchpad import Pad

BG, INK, SUB, GREEN, PALE = "#eef2f5", "#122a39", "#40596b", "#006958", "#cceee2"
FONT = "DejaVu Sans"


def button(parent, text, command, **kw):
    return tk.Button(
        parent,
        text=text,
        command=command,
        font=(FONT, 11, "bold"),
        bg="white",
        fg=INK,
        activebackground=PALE,
        activeforeground=INK,
        bd=0,
        highlightthickness=0,
        padx=kw.pop("padx", 13),
        pady=10,
        cursor="hand2",
        **kw,
    )


class App:
    def __init__(self, root, lex):
        self.root, self.lex = root, lex
        self.pad = self.choice = self.timer = None
        self.previous_word = False
        self.path = []
        root.title(tr("Decifre • Touchpad typing", "Decifre • Escrita no touchpad"))
        root.minsize(780, 590)
        root.configure(bg=BG)
        root.protocol("WM_DELETE_WINDOW", self.close)
        main = tk.Frame(root, bg=BG)
        main.pack(fill="both", expand=True, padx=24, pady=18)

        def row():
            f = tk.Frame(main, bg=BG)
            f.pack(fill="x", pady=5)
            return f

        top = row()
        tk.Label(top, text="Decifre", font=(FONT, 22, "bold"), fg=INK, bg=BG).pack(
            side="left"
        )
        self.toggle_btn = button(
            top, tr("F8   Enable touchpad", "F8   Ativar touchpad"), self.toggle
        )
        self.toggle_btn.configure(bg=GREEN, fg="white")
        self.toggle_btn.pack(side="right")
        button(top, tr("Copy text", "Copiar texto"), self.copy).pack(
            side="right", padx=10
        )
        self.info = tk.Label(main, text="", font=(FONT, 11), anchor="w", bg=BG, fg=SUB)
        self.info.pack(fill="x", pady=(4, 12))
        self.editor = tk.Text(
            main,
            wrap="word",
            font=(FONT, 17),
            height=3,
            width=58,
            padx=16,
            pady=12,
            fg=INK,
            bg="white",
            bd=0,
            highlightthickness=0,
            undo=True,
            autoseparators=False,
            insertbackground=GREEN,
        )
        self.editor.pack(fill="both", expand=True)
        self.editor.tag_configure("last", background=PALE)
        self.editor.bind("<KeyPress>", self.key)
        self.editor.bind("<ButtonPress-1>", self.reset)
        for event in ("<<Paste>>", "<<Cut>>", "<<Undo>>", "<<Redo>>"):
            self.editor.bind(event, self.reset)
        self.suggestions = []
        choices = row()
        for i in range(5):
            choices.columnconfigure(i, weight=1, uniform="slot")
            b = button(choices, "", lambda i=i: self.choose(i), width=1, padx=2)
            b.grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else 4, 0))
            self.suggestions.append(b)
        self.board = tk.Canvas(
            main, bg="#dce5ea", highlightthickness=0, width=840, height=300
        )
        self.board.pack(fill="both", expand=True, pady=(4, 10))
        self.board.bind("<Configure>", self.draw)
        self.board.bind("<ButtonPress-1>", self.mouse)
        self.board.bind("<B1-Motion>", self.mouse)
        self.board.bind("<ButtonRelease-1>", self.mouse_end)
        tk.Label(
            main,
            text=tr(
                "1–5   choose suggestion      •      Ctrl+Z   undo      •      Esc   release touchpad",
                "1–5   trocar sugestão      •      Ctrl+Z   desfazer      •      Esc   liberar touchpad",
            ),
            font=(FONT, 11),
            anchor="w",
            bg=BG,
            fg=SUB,
        ).pack(fill="x")
        root.bind("<F8>", self.toggle)
        self.editor.bind("<Control-Shift-C>", self.copy)
        root.bind("<Escape>", self.stop)
        root.bind("<FocusOut>", self.focus_out)
        root.report_callback_exception = self.error
        self.editor.focus_set()
        self.reset()
        self.stop()

    def error(self, kind, value, tb):
        self.stop()
        self.info.config(
            text=tr(f"Capture stopped. {value}", f"Captura interrompida. {value}")
        )

    def focus_out(self, event):
        if self.pad and (
            event.widget is self.root or self.root.focus_displayof() is None
        ):
            self.stop()

    def toggle(self, event=None):
        if self.pad:
            self.stop()
        else:
            self.editor.focus_set()
            self.path = []
            try:
                self.pad = Pad(grab=True)
                self.root.tk.createfilehandler(self.pad.fd, tk.READABLE, self.receive)
                self.toggle_btn.config(
                    text=tr("Esc   Release touchpad", "Esc   Liberar touchpad"),
                    bg="#9b3e25",
                )
                self.info.config(
                    text=tr(
                        "Touchpad active   •   Swipe a word and lift your finger. Tap for a single letter.",
                        "Touchpad ativo   •   Deslize uma palavra e levante o dedo. Toque para uma letra.",
                    )
                )
                self.arm_timeout()
                self.draw()
            except OSError as exc:
                self.stop()
                self.info.config(
                    text=tr(
                        f"Could not enable the touchpad. {exc}",
                        f"Falha ao ativar. {exc}",
                    )
                )
        return "break"

    def arm_timeout(self):
        if self.timer:
            self.root.after_cancel(self.timer)
        self.timer = self.root.after(120000, self.stop)

    def stop(self, event=None):
        if self.pad:
            try:
                self.root.tk.deletefilehandler(self.pad.fd)
            finally:
                self.pad.close()
                self.pad = None
        if self.timer:
            self.root.after_cancel(self.timer)
            self.timer = None
        self.path = []
        self.toggle_btn.config(
            text=tr("F8   Enable touchpad", "F8   Ativar touchpad"), bg=GREEN
        )
        self.info.config(
            text=tr(
                "Test mode   •   Drag across the keyboard below or press F8 to use the whole touchpad.",
                "Modo de teste   •   Arraste no teclado abaixo ou pressione F8 para usar a superfície inteira.",
            )
        )
        self.draw()
        return "break"

    def close(self):
        self.stop()
        self.root.destroy()

    def receive(self, fd, mask):
        if self.root.focus_displayof() is None:
            self.stop()
            return
        self.arm_timeout()
        for kind, pt in self.pad.read():
            if kind == "point":
                self.add(pt)
            elif kind == "end":
                self.finish()
            else:
                self.path = []
        self.draw()

    def mouse(self, event):
        if not self.pad:
            self.editor.focus_set()
            x = 10 * event.x / self.board.winfo_width()
            y = 3 * event.y / self.board.winfo_height()
            self.add((max(0, min(10, x)), max(0, min(3, y))))
            self.draw()

    def mouse_end(self, event):
        if not self.pad:
            self.finish()
            self.draw()

    def add(self, pt):
        if len(self.path) >= 2048:
            self.path = self.path[::2]
        if not self.path or pt != self.path[-1]:
            self.path.append(pt)

    def draw(self, event=None):
        c = self.board
        w, h = c.winfo_width() / 10, c.winfo_height() / 3
        if event is not None or not c.find_withtag("key"):
            c.delete("all")
            for ch, (x, y) in KEYS.items():
                c.create_rectangle(
                    (x - 0.46) * w,
                    (y - 0.45) * h,
                    (x + 0.46) * w,
                    (y + 0.45) * h,
                    fill="white",
                    outline="",
                    tags=("key", ch),
                )
                c.create_text(
                    x * w, y * h, text=ch.upper(), font=(FONT, 17, "bold"), fill=INK
                )
        c.delete("trace")
        c.itemconfigure("key", fill="white")
        if self.path:
            pts = [(x * w, y * h) for x, y in self.path]
            x, y = pts[-1]
            c.itemconfigure(nearest(self.path[-1]), fill=PALE)
            if len(pts) > 1:
                c.create_line(
                    *pts,
                    fill=GREEN,
                    width=5,
                    capstyle="round",
                    joinstyle="round",
                    tags="trace",
                )
            c.create_oval(
                x - 7, y - 7, x + 7, y + 7, fill=GREEN, outline="white", tags="trace"
            )

    def reset(self, event=None):
        if event is not None:
            self.previous_word = False
        self.choice = None
        self.editor.tag_remove("last", "1.0", "end")
        for i, b in enumerate(self.suggestions):
            b.config(
                text=f"{i + 1}   —", state="disabled", bg=BG, disabledforeground=SUB
            )

    def key(self, event):
        if (
            self.choice
            and event.char in ("1", "2", "3", "4", "5")
            and not event.state & 4
        ):
            self.choose(int(event.char) - 1)
            return "break"
        if event.keysym not in (
            "F8",
            "Escape",
            "Shift_L",
            "Shift_R",
            "Control_L",
            "Control_R",
        ):
            self.reset()
            if event.keysym in ("space", "Return", "BackSpace"):
                self.editor.edit_separator()

    def finish(self):
        points, self.path = self.path, []
        words, tap = self.lex.recognize(points)
        if not words:
            return
        self.reset()
        t = self.editor
        t.edit_separator()
        if t.tag_ranges("sel"):
            t.delete("sel.first", "sel.last")
        prefix = t.get("1.0", "insert")
        if (
            prefix
            and not prefix[-1].isspace()
            and prefix[-1] not in "([«“"
            and (not tap or self.previous_word)
        ):
            t.insert("insert", " ")
        if not prefix.strip() or prefix.rstrip().endswith((".", "!", "?")):
            words = [s[0].upper() + s[1:] for s in words]
        self.choice = (t.index("insert"), words)
        self.choose(0)
        self.previous_word = not tap
        t.edit_separator()

    def choose(self, i):
        if not self.choice:
            return
        start, words = self.choice
        if i >= len(words):
            return
        t = self.editor
        if t.tag_ranges("last"):
            t.delete("last.first", "last.last")
        t.insert(start, words[i], ("last",))
        t.mark_set("insert", f"{start}+{len(words[i])}c")
        t.see("insert")
        t.focus_set()
        for j, word in enumerate(words):
            self.suggestions[j].config(
                text=f"{j + 1}   {word}", state="normal", bg=PALE if j == i else "white"
            )

    def copy(self, event=None):
        s = self.editor.get("1.0", "end-1c")
        if not s:
            return
        if os.environ.get("WAYLAND_DISPLAY") and shutil.which("wl-copy"):
            subprocess.run(["wl-copy"], input=s.encode(), check=True, timeout=3)
        else:
            self.root.clipboard_clear()
            self.root.clipboard_append(s)
        self.info.config(
            text=tr(
                "Text copied. Press Ctrl+V to paste.",
                "Texto copiado. Use Ctrl+V no destino.",
            )
        )
        return "break"


if __name__ == "__main__":
    dictionary = Dictionary()
    root = tk.Tk()
    app = App(root, dictionary)
    try:
        root.mainloop()
    finally:
        if app.pad:
            app.pad.close()
