import tkinter as tk
from tkinter import messagebox
from base import BaseWindow
from styles import BG, TEXT_DIM, FONT, make_table
from db import get_conn


def open_report(master, title, description, sql):
    win = BaseWindow(master, title)
    win.geometry("860x500")
    tk.Label(win, text=description, bg=BG, fg=TEXT_DIM,
             font=FONT, wraplength=820).pack(padx=20, pady=8, anchor="w")
    try:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute(sql)
        rows = cur.fetchall()
        cols = [desc[0] for desc in cur.description]
        conn.close()
        fr, tree = make_table(win, cols)
        fr.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        for r in rows:
            tree.insert("", "end", values=r)
    except Exception as ex:
        messagebox.showerror("Помилка", str(ex), parent=win)


# ── REPORT DEFINITIONS ────────────────────────────────────────────────────────

REPORTS = [
    (
        "Звіт по кофейнях",
        "Кількість напоїв, середня/мін/макс ціна по кожній кофейні",
        """
        SELECT c.name AS кофейня, c.address AS адреса, c.rating AS рейтинг,
               COUNT(cd.drink_id) AS кількість_напоїв,
               ROUND(AVG(d.price), 2) AS середня_ціна,
               MIN(d.price) AS мін_ціна,
               MAX(d.price) AS макс_ціна
        FROM coffeeshop c
        LEFT JOIN coffeeshop_drink cd ON cd.coffeeshop_id = c.id
        LEFT JOIN drink d ON d.id = cd.drink_id
        GROUP BY c.id, c.name, c.address, c.rating
        ORDER BY c.rating DESC
        """
    ),
    (
        "Звіт по баристах",
        "Кількість напоїв, середня ціна та сумарний об'єм по кожному баристі",
        """
        SELECT e.full_name AS бариста, b.qualification AS кваліфікація,
               COUNT(bd.drink_id) AS кількість_напоїв,
               ROUND(AVG(d.price), 2) AS середня_ціна_напоїв,
               SUM(d.serving_volume) AS сумарний_обєм_мл
        FROM barista b
        JOIN employee e ON e.id = b.employee_id
        LEFT JOIN barista_drink bd ON bd.barista_id = b.id
        LEFT JOIN drink d ON d.id = bd.drink_id
        GROUP BY b.id, e.full_name, b.qualification
        ORDER BY кількість_напоїв DESC
        """
    ),
    (
        "Звіт по напоях",
        "Повна інформація: ціна, розробник, кількість та сумарний об'єм інгредієнтів",
        """
        SELECT d.name AS напій, d.price AS ціна,
               d.year_added AS рік_додавання,
               CASE WHEN d.is_alcoholic THEN 'Так' ELSE 'Ні' END AS алкогольний,
               d.serving_volume AS обєм_мл,
               dev.full_name AS розробник,
               COUNT(di.ingredient_id) AS кількість_інгредієнтів,
               SUM(di.volume) AS сумарний_обєм_інгредієнтів
        FROM drink d
        LEFT JOIN developer dev ON dev.id = d.developer_id
        LEFT JOIN drink_ingredient di ON di.drink_id = d.id
        GROUP BY d.id, d.name, d.price, d.year_added,
                 d.is_alcoholic, d.serving_volume, dev.full_name
        ORDER BY d.price DESC
        """
    ),
    (
        "Звіт по працівниках",
        "Всі працівники з роллю, кваліфікацією та кількістю кофеєнь",
        """
        SELECT e.full_name AS працівник,
               CASE WHEN m.id IS NOT NULL THEN 'Керівник'
                    WHEN b.id IS NOT NULL THEN 'Бариста'
                    ELSE 'Інший' END AS роль,
               COALESCE(b.qualification, '—') AS кваліфікація,
               COALESCE(m.office, '—') AS кабінет,
               m.year_of_appointment AS рік_призначення,
               COUNT(DISTINCT ec.coffee_shop_id) AS кількість_кофеєнь
        FROM employee e
        LEFT JOIN manager m ON m.employee_id = e.id
        LEFT JOIN barista b ON b.employee_id = e.id
        LEFT JOIN employee_coffeeshop ec ON ec.employee_id = e.id
        GROUP BY e.id, e.full_name, m.id, b.id,
                 b.qualification, m.office, m.year_of_appointment
        ORDER BY роль, e.full_name
        """
    ),
]
