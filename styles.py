import tkinter as tk
from tkinter import ttk

# ── COLORS ────────────────────────────────────────────────────────────────────
BG       = "#1e2820"
PANEL    = "#252f27"
ACCENT   = "#6a9e6f"
ACCENT2  = "#344a37"
TEXT     = "#e8efe8"
TEXT_DIM = "#7a9b7d"
ENTRY_BG = "#2d3d2f"
BTN_BG   = "#6a9e6f"
BTN_FG   = "#ffffff"
BTN_HOV  = "#528a57"

# ── FONTS ─────────────────────────────────────────────────────────────────────
FONT      = ("Segoe UI", 10)
FONT_BOLD = ("Segoe UI", 10, "bold")
FONT_H1   = ("Segoe UI", 18, "bold")
FONT_H2   = ("Segoe UI", 13, "bold")


def style_btn(btn, small=False):
    f = ("Segoe UI", 9) if small else FONT_BOLD
    btn.configure(
        bg=BTN_BG, fg=BTN_FG, font=f,
        relief="flat", bd=0, cursor="hand2",
        padx=12, pady=6,
        activebackground=BTN_HOV, activeforeground=BTN_FG
    )


def style_entry(e):
    e.configure(bg=ENTRY_BG, fg=TEXT, insertbackground=TEXT,
                relief="flat", font=FONT, bd=0)


def make_table(parent, cols):
    frame = tk.Frame(parent, bg=BG)
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Custom.Treeview",
                    background=PANEL, foreground=TEXT,
                    fieldbackground=PANEL, rowheight=26,
                    font=FONT)
    style.configure("Custom.Treeview.Heading",
                    background=ACCENT2, foreground=TEXT,
                    font=FONT_BOLD, relief="flat")
    style.map("Custom.Treeview", background=[("selected", ACCENT)])

    tree = ttk.Treeview(frame, columns=cols, show="headings",
                        style="Custom.Treeview")
    for c in cols:
        tree.heading(c, text=c)
        tree.column(c, width=140, anchor="center")

    sb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=sb.set)
    tree.pack(side="left", fill="both", expand=True)
    sb.pack(side="right", fill="y")
    return frame, tree
