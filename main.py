import sys
import os
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "forms"))

import tkinter as tk
from styles import (BG, ACCENT, ACCENT2, TEXT, BTN_FG,
                    FONT, FONT_BOLD, FONT_H1, FONT_H2, style_btn)
from forms.employee   import EmployeeForm
from forms.manager    import ManagerForm
from forms.barista    import BaristaForm
from forms.coffeeshop import CoffeeshopForm
from forms.drink      import DrinkForm
from forms.other      import DeveloperForm, IngredientForm
from queries import QueryWindow, QUERIES
from reports import open_report, REPORTS


class MainMenu(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Мережа кофеєнь — Головне меню")
        self.configure(bg=BG)
        self.geometry("820x700")
        self.resizable(False, False)
        self._build()

    def _build(self):
        # ── Header ──
        hdr = tk.Frame(self, bg=ACCENT, pady=18)
        hdr.pack(fill="x")
        tk.Label(hdr, text="Мережа кофеєнь",
                 bg=ACCENT, fg=BTN_FG, font=FONT_H1).pack()
        tk.Label(hdr, text="Система управління базою даних",
                 bg=ACCENT, fg=BTN_FG, font=FONT).pack()

        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=30, pady=20)

        # ── Forms ──
        self._section(body, "Форми введення даних")
        forms_grid = tk.Frame(body, bg=BG)
        forms_grid.pack(fill="x", pady=(0, 16))

        form_btns = [
            ("Працівники",    lambda: EmployeeForm(self)),
            ("Керівники",   lambda: ManagerForm(self)),
            ("Баристи",       lambda: BaristaForm(self)),
            ("Кофейні",       lambda: CoffeeshopForm(self)),
            ("Напої",         lambda: DrinkForm(self)),
            ("Розробники",  lambda: DeveloperForm(self)),
            ("Інгредієнти",   lambda: IngredientForm(self)),
        ]
        for i, (txt, cmd) in enumerate(form_btns):
            b = tk.Button(forms_grid, text=txt, command=cmd, width=20)
            style_btn(b)
            b.grid(row=i // 4, column=i % 4, padx=6, pady=4, sticky="ew")

        # ── Queries ──
        self._section(body, "Запити")
        q_frame = tk.Frame(body, bg=BG)
        q_frame.pack(fill="x", pady=(0, 16))

        for i, (txt, desc, fn, params) in enumerate(QUERIES):
            b = tk.Button(q_frame, text=txt, width=36,
                          command=lambda t=txt, d=desc, f=fn, p=params:
                          QueryWindow(self, t, d, f, p))
            style_btn(b, small=True)
            b.grid(row=i // 2, column=i % 2, padx=6, pady=4, sticky="ew")

        # ── Reports ──
        self._section(body, "Звіти")
        r_frame = tk.Frame(body, bg=BG)
        r_frame.pack(fill="x")

        for i, (txt, desc, sql) in enumerate(REPORTS):
            b = tk.Button(r_frame, text=txt, width=36,
                          command=lambda t=txt, d=desc, s=sql:
                          open_report(self, t, d, s))
            style_btn(b, small=True)
            b.grid(row=i // 2, column=i % 2, padx=6, pady=4, sticky="ew")

    def _section(self, parent, title):
        tk.Label(parent, text=title, bg=BG, fg=ACCENT,
                 font=FONT_H2).pack(anchor="w", pady=(8, 4))
        tk.Frame(parent, bg=ACCENT2, height=1).pack(fill="x", pady=(0, 8))


if __name__ == "__main__":
    app = MainMenu()
    app.mainloop()
