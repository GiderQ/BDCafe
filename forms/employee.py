from tkinter import messagebox
from base import CRUDForm
from db import get_conn


class EmployeeForm(CRUDForm):
    def __init__(self, master):
        self._emp_map = {}
        super().__init__(master, "Працівники")

    def _columns(self):
        return ["ID", "ПІБ", "ID Card", "Розклад", "Керівник"]

    def _build_fields(self, p):
        self._field(p, "ПІБ", "full_name")
        self._field(p, "ID Card", "id_card")
        self._field(p, "Розклад", "schedule")
        self._load_emp_map()
        self._combo(p, "Керівник", "supervisor_id",
                    [""] + list(self._emp_map.keys()))

    def _load_emp_map(self):
        try:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("SELECT id, full_name FROM employee ORDER BY full_name")
            self._emp_map = {row[1]: row[0] for row in cur.fetchall()}
            conn.close()
        except:
            pass

    def load(self):
        try:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("""
                SELECT e.id, e.full_name, e.id_card, e.schedule, s.full_name
                FROM employee e
                LEFT JOIN employee s ON s.id = e.supervisor_id
                ORDER BY e.id
            """)
            self._fill_tree(cur.fetchall())
            conn.close()
        except Exception as ex:
            self._show_err(ex)

    def _insert(self):
        try:
            sup_name = self.combos["supervisor_id"].get()
            sup_id = self._emp_map.get(sup_name) if sup_name else None
            conn = get_conn()
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO employee(full_name,id_card,schedule,supervisor_id) VALUES(%s,%s,%s,%s)",
                (self._get("full_name"), self._get("id_card"),
                 self._get("schedule"), sup_id)
            )
            conn.commit(); conn.close()
            self._ok("Працівника додано")
        except Exception as ex:
            self._show_err(ex)

    def _on_select(self, event):
        sel = self.tree.selection()
        if not sel: return
        vals = self.tree.item(sel[0])["values"]
        self.selected_id = vals[0]
        self._set("full_name", vals[1])
        self._set("id_card", vals[2])
        self._set("schedule", vals[3])
        self.combos["supervisor_id"].set(vals[4] if vals[4] else "")

    def _update(self):
        if not hasattr(self, "selected_id"): return
        try:
            sup_name = self.combos["supervisor_id"].get()
            sup_id = self._emp_map.get(sup_name) if sup_name else None
            conn = get_conn()
            cur = conn.cursor()
            cur.execute(
                "UPDATE employee SET full_name=%s,id_card=%s,schedule=%s,supervisor_id=%s WHERE id=%s",
                (self._get("full_name"), self._get("id_card"),
                 self._get("schedule"), sup_id, self.selected_id)
            )
            conn.commit(); conn.close()
            self._ok("Оновлено")
        except Exception as ex:
            self._show_err(ex)

    def _delete(self):
        if not hasattr(self, "selected_id"): return
        if not messagebox.askyesno("Видалити?", "Видалити працівника?", parent=self): return
        try:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("DELETE FROM employee WHERE id=%s", (self.selected_id,))
            conn.commit(); conn.close()
            self._ok("Видалено")
        except Exception as ex:
            self._show_err(ex)
