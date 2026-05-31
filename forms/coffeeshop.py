from tkinter import messagebox
from base import CRUDForm
from db import get_conn


class CoffeeshopForm(CRUDForm):
    def __init__(self, master):
        self._mgr_map = {}
        super().__init__(master, "Кофейні")

    def _columns(self):
        return ["ID", "Назва", "Код", "Адреса", "Рейтинг", "Керівник"]

    def _build_fields(self, p):
        self._field(p, "Назва", "name")
        self._field(p, "Код", "code")
        self._field(p, "Адреса", "address")
        self._field(p, "Рейтинг (1-5)", "rating")
        self._load_mgr_map()
        self._combo(p, "Керівник", "manager_id", list(self._mgr_map.keys()))

    def _load_mgr_map(self):
        try:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("""
                SELECT m.id, e.full_name FROM manager m
                JOIN employee e ON e.id = m.employee_id
                ORDER BY e.full_name
            """)
            self._mgr_map = {row[1]: row[0] for row in cur.fetchall()}
            conn.close()
        except:
            pass

    def load(self):
        try:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("""
                SELECT c.id, c.name, c.code, c.address, c.rating, e.full_name
                FROM coffeeshop c
                LEFT JOIN manager m ON m.id = c.manager_id
                LEFT JOIN employee e ON e.id = m.employee_id
                ORDER BY c.id
            """)
            self._fill_tree(cur.fetchall())
            conn.close()
        except Exception as ex:
            self._show_err(ex)

    def _insert(self):
        try:
            mgr_name = self.combos["manager_id"].get()
            mgr_id = self._mgr_map.get(mgr_name)
            conn = get_conn()
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO coffeeshop(name,code,address,rating,manager_id) VALUES(%s,%s,%s,%s,%s)",
                (self._get("name"), self._get("code"), self._get("address"),
                 self._get("rating") or None, mgr_id)
            )
            conn.commit(); conn.close()
            self._ok("Кофейню додано")
        except Exception as ex:
            self._show_err(ex)

    def _on_select(self, event):
        sel = self.tree.selection()
        if not sel: return
        vals = self.tree.item(sel[0])["values"]
        self.selected_id = vals[0]
        self._set("name", vals[1]); self._set("code", vals[2])
        self._set("address", vals[3]); self._set("rating", vals[4])
        self.combos["manager_id"].set(vals[5] if vals[5] else "")

    def _update(self):
        if not hasattr(self, "selected_id"): return
        try:
            mgr_name = self.combos["manager_id"].get()
            mgr_id = self._mgr_map.get(mgr_name)
            conn = get_conn()
            cur = conn.cursor()
            cur.execute(
                "UPDATE coffeeshop SET name=%s,code=%s,address=%s,rating=%s,manager_id=%s WHERE id=%s",
                (self._get("name"), self._get("code"), self._get("address"),
                 self._get("rating") or None, mgr_id, self.selected_id)
            )
            conn.commit(); conn.close()
            self._ok("Оновлено")
        except Exception as ex:
            self._show_err(ex)

    def _delete(self):
        if not hasattr(self, "selected_id"): return
        if not messagebox.askyesno("Видалити?", "Видалити кофейню?", parent=self): return
        try:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("DELETE FROM coffeeshop WHERE id=%s", (self.selected_id,))
            conn.commit(); conn.close()
            self._ok("Видалено")
        except Exception as ex:
            self._show_err(ex)
