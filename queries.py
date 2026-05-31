import tkinter as tk
from tkinter import messagebox
from base import BaseWindow
from styles import (BG, ACCENT2, TEXT, TEXT_DIM, ENTRY_BG,
                    FONT, FONT_BOLD, style_btn, make_table)
from db import get_conn


class QueryWindow(BaseWindow):
    def __init__(self, master, title, description, sql_fn, param_labels=None):
        super().__init__(master, title)
        self.geometry("860x520")
        self.sql_fn = sql_fn
        self.params = []

        tk.Label(self, text=description, bg=BG, fg=TEXT_DIM,
                 font=FONT, wraplength=820, justify="left").pack(padx=20, pady=(5, 0), anchor="w")

        if param_labels:
            pf = tk.Frame(self, bg=BG)
            pf.pack(fill="x", padx=20, pady=8)
            for lbl in param_labels:
                tk.Label(pf, text=lbl, bg=BG, fg=TEXT, font=FONT).pack(side="left")
                e = tk.Entry(pf, width=16, bg=ENTRY_BG, fg=TEXT,
                             insertbackground=TEXT, relief="flat")
                e.pack(side="left", padx=(4, 16))
                self.params.append(e)

        run_btn = tk.Button(self, text="▶  Виконати запит", command=self._run)
        style_btn(run_btn)
        run_btn.pack(pady=6)

        self.tbl_frame = tk.Frame(self, bg=BG)
        self.tbl_frame.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        self.tree = None

    def _run(self):
        try:
            vals = [p.get().strip() for p in self.params]
            conn = get_conn()
            cur = conn.cursor()
            self.sql_fn(cur, vals)
            rows = cur.fetchall()
            cols = [desc[0] for desc in cur.description]
            conn.close()

            if self.tree:
                self.tree.destroy()
            fr, self.tree = make_table(self.tbl_frame, cols)
            fr.pack(fill="both", expand=True)
            for r in rows:
                self.tree.insert("", "end", values=r)
        except Exception as ex:
            messagebox.showerror("Помилка", str(ex), parent=self)


# ── SQL FUNCTIONS ─────────────────────────────────────────────────────────────

def q1(cur, v):
    """Напої дорожче X гривень"""
    cur.execute("""
        SELECT d.name AS напій, d.price AS ціна,
               d.serving_volume AS обєм_мл, dev.full_name AS розробник
        FROM drink d
        LEFT JOIN developer dev ON dev.id = d.developer_id
        WHERE d.price > %s
        ORDER BY d.price DESC
    """, (v[0] or 0,))

def q2(cur, v):
    """Баристи з вказаною кваліфікацією"""
    cur.execute("""
        SELECT e.full_name AS бариста, b.qualification AS кваліфікація,
               c.name AS кофейня
        FROM barista b
        JOIN employee e ON e.id = b.employee_id
        LEFT JOIN employee_coffeeshop ec ON ec.employee_id = e.id
        LEFT JOIN coffeeshop c ON c.id = ec.coffee_shop_id
        WHERE b.qualification = %s
        ORDER BY e.full_name
    """, (v[0],))

def q3(cur, v):
    """Кофейні з рейтингом не нижче X"""
    cur.execute("""
        SELECT c.name AS кофейня, c.address AS адреса,
               c.rating AS рейтинг, e.full_name AS керівник
        FROM coffeeshop c
        LEFT JOIN manager m ON m.id = c.manager_id
        LEFT JOIN employee e ON e.id = m.employee_id
        WHERE c.rating >= %s
        ORDER BY c.rating DESC
    """, (v[0] or 0,))

def q4(cur, v):
    """Напої додані після вказаного року"""
    cur.execute("""
        SELECT d.name AS напій, d.year_added AS рік_додавання,
               d.price AS ціна,
               CASE WHEN d.is_alcoholic THEN 'Так' ELSE 'Ні' END AS алкогольний
        FROM drink d
        WHERE d.year_added >= %s
        ORDER BY d.year_added
    """, (v[0] or 2000,))

def q5(cur, v):
    """Інгредієнти вказаного напою"""
    cur.execute("""
        SELECT i.name AS інгредієнт,
               di.preparation_order AS порядок,
               di.volume AS обєм_мл
        FROM drink d
        JOIN drink_ingredient di ON di.drink_id = d.id
        JOIN ingredient i ON i.id = di.ingredient_id
        WHERE d.name ILIKE %s
        ORDER BY di.preparation_order
    """, (f"%{v[0]}%",))

def q6(cur, v):
    """Кофейні зі спільним меню з вказаною кофейнею (множинне порівняння)"""
    cur.execute("""
        SELECT c.name AS кофейня, c.address AS адреса, c.rating AS рейтинг
        FROM coffeeshop c
        WHERE c.name != %s
          AND NOT EXISTS (
              SELECT cd.drink_id FROM coffeeshop_drink cd
              JOIN coffeeshop ref ON ref.name = %s
              JOIN coffeeshop_drink rcd ON rcd.coffeeshop_id = ref.id
                                       AND rcd.drink_id = cd.drink_id
              WHERE cd.coffeeshop_id = c.id
              HAVING COUNT(*) = 0
          )
          AND EXISTS (
              SELECT 1 FROM coffeeshop_drink cd2
              JOIN coffeeshop ref2 ON ref2.name = %s
              JOIN coffeeshop_drink rcd2 ON rcd2.coffeeshop_id = ref2.id
              WHERE cd2.coffeeshop_id = c.id
                AND rcd2.drink_id = cd2.drink_id
          )
        ORDER BY c.name
    """, (v[0], v[0], v[0]))

def q7(cur, v):
    """Баристи що вміють готувати всі напої вказаного баристи (множинне порівняння)"""
    cur.execute("""
        SELECT e.full_name AS бариста, b.qualification AS кваліфікація
        FROM barista b
        JOIN employee e ON e.id = b.employee_id
        WHERE e.full_name != %s
          AND NOT EXISTS (
              SELECT bd_ref.drink_id
              FROM barista_drink bd_ref
              JOIN barista b_ref ON b_ref.id = bd_ref.barista_id
              JOIN employee e_ref ON e_ref.id = b_ref.employee_id
              WHERE e_ref.full_name = %s
                AND NOT EXISTS (
                    SELECT 1 FROM barista_drink bd2
                    WHERE bd2.barista_id = b.id
                      AND bd2.drink_id = bd_ref.drink_id
                )
          )
        ORDER BY e.full_name
    """, (v[0], v[0]))


# ── QUERY DEFINITIONS ─────────────────────────────────────────────────────────

QUERIES = [
    ("1. Напої дорожче X грн",
     "Напої, ціна яких перевищує задану суму, з інформацією про розробника",
     q1, ["Мінімальна ціна: "]),
    ("2. Баристи з кваліфікацією X",
     "Баристи з вказаною кваліфікацією та їх кофейні",
     q2, ["Кваліфікація (Junior/Middle/Senior): "]),
    ("3. Кофейні з рейтингом ≥ X",
     "Кофейні з рейтингом не нижче заданого, з керівником",
     q3, ["Мінімальний рейтинг: "]),
    ("4. Напої додані після року X",
     "Напої, додані до меню починаючи з вказаного року",
     q4, ["Рік (наприклад 2021): "]),
    ("5. Інгредієнти напою X",
     "Склад та порядок приготування вказаного напою",
     q5, ["Назва напою: "]),
    ("6. Кофейні зі спільним меню з X",
     "Множинне порівняння: кофейні, що мають хоча б один спільний напій з вказаною кофейнею",
     q6, ["Назва кофейні: "]),
    ("7. Баристи що вміють все як X",
     "Множинне порівняння: баристи, що вміють готувати всі напої вказаного баристи",
     q7, ["ПІБ баристи: "]),
]
