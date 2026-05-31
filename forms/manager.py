from tkinter import messagebox
from base import CRUDForm
from db import get_conn


class ManagerForm(CRUDForm):
    def __init__(self, master):
        self._emp_map = {}
        super().__init__(master, "Керівники")

    def _columns(self):
        return ["ID", "Працівник", "Рік призначення", "Кабінет"]

    def _build_fields(self, p):
        self._load_emp_map()
        self._combo(p, "Працівник", "employee_id", list(self._emp_map.keys()))
        self._field(p, "Рік призначення", "year")
        self._field(p, "Кабінет", "office")

    def _load_emp_map(self):
        try:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("""
                SELECT e.id, e.full_name FROM employee e
                LEFT JOIN manager m ON m.employee_id = e.id
                WHERE m.id IS NULL ORDER BY e.full_name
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
                SELECT m.id, e.full_name, m.year_of_appointment, m.office
                FROM manager m JOIN employee e ON e.id = m.employee_id
                ORDER BY m.id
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
                "INSERT INTO manager(employee_id,year_of_appointment,office) VALUES(%s,%s,%s)",
                (emp_id, self._get("year"), self._get("office"))
            )
            conn.commit(); conn.close()
            self._ok("Керівника додано")
        except Exception as ex:
            self._show_err(ex)

    def _on_select(self, event):
        sel = self.tree.selection()
        if not sel: return
        vals = self.tree.item(sel[0])["values"]
        self.selected_id = vals[0]
        self.combos["employee_id"].set(vals[1])
        self._set("year", vals[2])
        self._set("office", vals[3])

    def _update(self):
        if not hasattr(self, "selected_id"): return
        try:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute(
                "UPDATE manager SET year_of_appointment=%s,office=%s WHERE id=%s",
                (self._get("year"), self._get("office"), self.selected_id)
            )
            conn.commit(); conn.close()
            self._ok("Оновлено")
        except Exception as ex:
            self._show_err(ex)

    def _delete(self):
        if not hasattr(self, "selected_id"): return
        if not messagebox.askyesno("Видалити?", "Видалити керівника?", parent=self): return
        try:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("DELETE FROM manager WHERE id=%s", (self.selected_id,))
            conn.commit(); conn.close()
            self._ok("Видалено")
        except Exception as ex:
            self._show_err(ex)
