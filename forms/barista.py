from tkinter import messagebox
from base import CRUDForm
from db import get_conn


class BaristaForm(CRUDForm):
    def __init__(self, master):
        self._emp_map = {}
        super().__init__(master, "Баристи")

    def _columns(self):
        return ["ID", "Працівник", "Кваліфікація"]

    def _build_fields(self, p):
        self._load_emp_map()
        self._combo(p, "Працівник", "employee_id", list(self._emp_map.keys()))
        self._combo(p, "Кваліфікація", "qualification", ["Junior", "Middle", "Senior"])

    def _load_emp_map(self):
        try:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("""
                SELECT e.id, e.full_name FROM employee e
                LEFT JOIN barista b ON b.employee_id = e.id
                WHERE b.id IS NULL ORDER BY e.full_name
            """)
            self._emp_map = {row[1]: row[0] for row in cur.fetchall()}
            conn.close()
        except:
            pass

    def load(self):
        try:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("""
                SELECT b.id, e.full_name, b.qualification
                FROM barista b JOIN employee e ON e.id = b.employee_id
                ORDER BY b.id
            """)
            self._fill_tree(cur.fetchall())
            conn.close()
        except Exception as ex:
            self._show_err(ex)

    def _insert(self):
        try:
            emp_name = self.combos["employee_id"].get()
            emp_id = self._emp_map.get(emp_name)
            if not emp_id:
                messagebox.showwarning("Увага", "Оберіть працівника", parent=self)
                return
            conn = get_conn()
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO barista(employee_id,qualification) VALUES(%s,%s)",
                (emp_id, self.combos["qualification"].get())
            )
            conn.commit(); conn.close()
            self._ok("Баристу додано")
        except Exception as ex:
            self._show_err(ex)

    def _on_select(self, event):
        sel = self.tree.selection()
        if not sel: return
        vals = self.tree.item(sel[0])["values"]
        self.selected_id = vals[0]
        self.combos["employee_id"].set(vals[1])
        self.combos["qualification"].set(vals[2])

    def _update(self):
        if not hasattr(self, "selected_id"): return
        try:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute(
                "UPDATE barista SET qualification=%s WHERE id=%s",
                (self.combos["qualification"].get(), self.selected_id)
            )
            conn.commit(); conn.close()
            self._ok("Оновлено")
        except Exception as ex:
            self._show_err(ex)

    def _delete(self):
        if not hasattr(self, "selected_id"): return
        if not messagebox.askyesno("Видалити?", "Видалити баристу?", parent=self): return
        try:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("DELETE FROM barista WHERE id=%s", (self.selected_id,))
            conn.commit(); conn.close()
            self._ok("Видалено")
        except Exception as ex:
            self._show_err(ex)
