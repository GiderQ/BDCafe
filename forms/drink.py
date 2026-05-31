from tkinter import messagebox
from base import CRUDForm
from db import get_conn


class DrinkForm(CRUDForm):
    def __init__(self, master):
        self._dev_map = {}
        super().__init__(master, "Напої")

    def _columns(self):
        return ["ID", "Назва", "Ціна", "Рік", "Алкоголь", "Об'єм", "Розробник"]

    def _build_fields(self, p):
        self._field(p, "Назва", "name")
        self._field(p, "Ціна", "price")
        self._field(p, "Рік додавання", "year_added")
        self._combo(p, "Алкогольний?", "is_alcoholic", ["Ні", "Так"])
        self._field(p, "Об'єм порції (мл)", "serving_volume")
        self._load_dev_map()
        self._combo(p, "Розробник", "developer_id", list(self._dev_map.keys()))

    def _load_dev_map(self):
        try:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("SELECT id, full_name FROM developer ORDER BY full_name")
            self._dev_map = {row[1]: row[0] for row in cur.fetchall()}
            conn.close()
        except:
            pass

    def load(self):
        try:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("""
                SELECT d.id, d.name, d.price, d.year_added,
                       CASE WHEN d.is_alcoholic THEN 'Так' ELSE 'Ні' END,
                       d.serving_volume, dev.full_name
                FROM drink d
                LEFT JOIN developer dev ON dev.id = d.developer_id
                ORDER BY d.id
            """)
            self._fill_tree(cur.fetchall())
            conn.close()
        except Exception as ex:
            self._show_err(ex)

    def _insert(self):
        try:
            dev_name = self.combos["developer_id"].get()
            dev_id = self._dev_map.get(dev_name)
            alc = self.combos["is_alcoholic"].get() == "Так"
            conn = get_conn()
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO drink(name,price,year_added,is_alcoholic,serving_volume,developer_id) VALUES(%s,%s,%s,%s,%s,%s)",
                (self._get("name"), self._get("price"), self._get("year_added"),
                 alc, self._get("serving_volume"), dev_id)
            )
            conn.commit(); conn.close()
            self._ok("Напій додано")
        except Exception as ex:
            self._show_err(ex)

    def _on_select(self, event):
        sel = self.tree.selection()
        if not sel: return
        vals = self.tree.item(sel[0])["values"]
        self.selected_id = vals[0]
        self._set("name", vals[1]); self._set("price", vals[2])
        self._set("year_added", vals[3])
        self.combos["is_alcoholic"].set(vals[4])
        self._set("serving_volume", vals[5])
        self.combos["developer_id"].set(vals[6] if vals[6] else "")

    def _update(self):
        if not hasattr(self, "selected_id"): return
        try:
            dev_name = self.combos["developer_id"].get()
            dev_id = self._dev_map.get(dev_name)
            alc = self.combos["is_alcoholic"].get() == "Так"
            conn = get_conn()
            cur = conn.cursor()
            cur.execute(
                "UPDATE drink SET name=%s,price=%s,year_added=%s,is_alcoholic=%s,serving_volume=%s,developer_id=%s WHERE id=%s",
                (self._get("name"), self._get("price"), self._get("year_added"),
                 alc, self._get("serving_volume"), dev_id, self.selected_id)
            )
            conn.commit(); conn.close()
            self._ok("Оновлено")
        except Exception as ex:
            self._show_err(ex)

    def _delete(self):
        if not hasattr(self, "selected_id"): return
        if not messagebox.askyesno("Видалити?", "Видалити напій?", parent=self): return
        try:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("DELETE FROM drink WHERE id=%s", (self.selected_id,))
            conn.commit(); conn.close()
            self._ok("Видалено")
        except Exception as ex:
            self._show_err(ex)
