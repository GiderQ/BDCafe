import tkinter as tk
from tkinter import ttk, messagebox
from styles import (BG, PANEL, ACCENT, ACCENT2, TEXT, TEXT_DIM,
                    ENTRY_BG, FONT, FONT_BOLD, FONT_H2,
                    style_btn, style_entry, make_table)


class BaseWindow(tk.Toplevel):
    def __init__(self, master, title):
        super().__init__(master)
        self.title(title)
        self.configure(bg=BG)
        self.resizable(True, True)

        hdr = tk.Frame(self, bg=ACCENT2, pady=10)
        hdr.pack(fill="x")
        tk.Label(hdr, text=title, bg=ACCENT2, fg=TEXT,
                 font=FONT_H2).pack(side="left", padx=20)
        back = tk.Button(hdr, text="<- Головне меню", command=self.destroy)
        style_btn(back, small=True)
        back.pack(side="right", padx=10)


class CRUDForm(BaseWindow):
    def __init__(self, master, title):
        super().__init__(master, title)
        self.geometry("900x600")
        self._build_ui()
        self.load()

    def _build_ui(self):
        main = tk.Frame(self, bg=BG)
        main.pack(fill="both", expand=True, padx=15, pady=10)

        # ── left: form panel ──
        left = tk.Frame(main, bg=PANEL, padx=15, pady=15, width=280)
        left.pack(side="left", fill="y", padx=(0, 10))
        left.pack_propagate(False)

        tk.Label(left, text="Редагування", bg=PANEL, fg=ACCENT,
                 font=FONT_BOLD).pack(anchor="w", pady=(0, 10))

        self.entries = {}
        self.combos  = {}
        self._build_fields(left)

        btn_frame = tk.Frame(left, bg=PANEL)
        btn_frame.pack(fill="x", pady=10)
        for txt, cmd in [("Додати",   self._insert),
                         ("Оновити",  self._update),
                         ("Видалити", self._delete),
                         ("Очистити", self._clear)]:
            b = tk.Button(btn_frame, text=txt, command=cmd, width=12)
            style_btn(b, small=True)
            b.pack(pady=3, fill="x")

        # ── right: table ──
        right = tk.Frame(main, bg=BG)
        right.pack(side="left", fill="both", expand=True)

        tbl_frame, self.tree = make_table(right, self._columns())
        tbl_frame.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

    # ── helpers ──────────────────────────────────────────────────────────────

    def _field(self, parent, label, key):
        tk.Label(parent, text=label, bg=PANEL, fg=TEXT_DIM, font=FONT).pack(anchor="w")
        e = tk.Entry(parent, width=28)
        style_entry(e)
        e.pack(fill="x", pady=(0, 8))
        self.entries[key] = e
        return e

    def _combo(self, parent, label, key, values):
        tk.Label(parent, text=label, bg=PANEL, fg=TEXT_DIM, font=FONT).pack(anchor="w")
        c = ttk.Combobox(parent, values=values, width=26, state="readonly")
        c.pack(fill="x", pady=(0, 8))
        self.combos[key] = c
        return c

    def _get(self, key):
        return self.entries[key].get().strip()

    def _set(self, key, val):
        self.entries[key].delete(0, tk.END)
        self.entries[key].insert(0, val if val is not None else "")

    def _clear(self):
        for e in self.entries.values():
            e.delete(0, tk.END)
        for c in self.combos.values():
            c.set("")

    def _fill_tree(self, rows):
        self.tree.delete(*self.tree.get_children())
        for r in rows:
            self.tree.insert("", "end", values=r)

    def _show_err(self, e):
        messagebox.showerror("Помилка", str(e), parent=self)

    def _ok(self, msg="Збережено"):
        messagebox.showinfo("Успіх", msg, parent=self)
        self.load()
        self._clear()

    # ── to override ──────────────────────────────────────────────────────────

    def _columns(self):      return []
    def _build_fields(self, parent): pass
    def load(self):          pass
    def _insert(self):       pass
    def _update(self):       pass
    def _delete(self):       pass
    def _on_select(self, e): pass
