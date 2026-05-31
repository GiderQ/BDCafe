from tkinter import messagebox
from base import CRUDForm
from db import get_conn


class DeveloperForm(CRUDForm):
    def __init__(self, master):
        super().__init__(master, "Розробники")

    def _columns(self):
        return ["ID", "ПІБ", "ID Card"]

    def _build_fields(self, p):
        self._field(p, "ПІБ", "full_name")
        self._field(p, "ID Card", "id_card")

    def load(self):
        try:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("SELECT id, full_name, id_card FROM developer ORDER BY id")
            self._fill_tree(cur.fetchall())
            conn.close()
        except Exception as ex:
            self._show_err(ex)

    def _insert(self):
        try:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("INSERT INTO developer(full_name,id_card) VALUES(%s,%s)",
                        (self._get("full_name"), self._get("id_card")))
            conn.commit(); conn.close()
            self._ok("Розробника додано")
        except Exception as ex:
            self._show_err(ex)

    def _on_select(self, event):
        sel = self.tree.selection()
        if not sel: return
        vals = self.tree.item(sel[0])["values"]
        self.selected_id = vals[0]
        self._set("full_name", vals[1])
        self._set("id_card", vals[2])

    def _update(self):
        if not hasattr(self, "selected_id"): return
        try:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("UPDATE developer SET full_name=%s,id_card=%s WHERE id=%s",
                        (self._get("full_name"), self._get("id_card"), self.selected_id))
            conn.commit(); conn.close()
            self._ok("Оновлено")
        except Exception as ex:
            self._show_err(ex)

    def _delete(self):
        if not hasattr(self, "selected_id"): return
        if not messagebox.askyesno("Видалити?", "Видалити розробника?", parent=self): return
        try:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("DELETE FROM developer WHERE id=%s", (self.selected_id,))
            conn.commit(); conn.close()
            self._ok("Видалено")
        except Exception as ex:
            self._show_err(ex)


class IngredientForm(CRUDForm):
    def __init__(self, master):
        super().__init__(master, "Інгредієнти")

    def _columns(self):
        return ["ID", "Назва"]

    def _build_fields(self, p):
        self._field(p, "Назва", "name")

    def load(self):
        try:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("SELECT id, name FROM ingredient ORDER BY id")
            self._fill_tree(cur.fetchall())
            conn.close()
        except Exception as ex:
            self._show_err(ex)

    def _insert(self):
        try:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("INSERT INTO ingredient(name) VALUES(%s)", (self._get("name"),))
            conn.commit(); conn.close()
            self._ok("Інгредієнт додано")
        except Exception as ex:
            self._show_err(ex)

    def _on_select(self, event):
        sel = self.tree.selection()
        if not sel: return
        vals = self.tree.item(sel[0])["values"]
        self.selected_id = vals[0]
        self._set("name", vals[1])

    def _update(self):
        if not hasattr(self, "selected_id"): return
        try:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("UPDATE ingredient SET name=%s WHERE id=%s",
                        (self._get("name"), self.selected_id))
            conn.commit(); conn.close()
            self._ok("Оновлено")
        except Exception as ex:
            self._show_err(ex)

    def _delete(self):
        if not hasattr(self, "selected_id"): return
        if not messagebox.askyesno("Видалити?", "Видалити інгредієнт?", parent=self): return
        try:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("DELETE FROM ingredient WHERE id=%s", (self.selected_id,))
            conn.commit(); conn.close()
            self._ok("Видалено")
        except Exception as ex:
            self._show_err(ex)
