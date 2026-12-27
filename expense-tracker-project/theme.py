"""theme.py — colours, common widgets aur chart (sab screens share karti hain)."""

import tkinter as tk
from tkinter import ttk

try:
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    from matplotlib.figure import Figure
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False

BG = "#181a26"
CARD = "#23263a"
INK = "#f0dccd"
ACCENT = "#e8a33d"
MUTED = "#9a97ad"


def apply_style(root):
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure("Treeview", background=CARD, foreground=INK,
                    fieldbackground=CARD, rowheight=26, font=("Segoe UI", 10))
    style.configure("Treeview.Heading", background="#2e324e", foreground=INK,
                    font=("Segoe UI", 10, "bold"))
    style.configure("TCombobox", fieldbackground=CARD, foreground="#181a26",
                    arrowcolor=INK)
    style.map("TCombobox", fieldbackground=[("readonly", CARD)],
              foreground=[("readonly", INK)])


def label(parent, text, size=11, bold=False, colour=INK):
    return tk.Label(parent, text=text, bg=parent["bg"], fg=colour,
                    font=("Segoe UI", size, "bold" if bold else "normal"))


def entry(parent, show=None):
    return tk.Entry(parent, bg=CARD, fg=INK, insertbackground=INK,
                    relief="flat", font=("Segoe UI", 11), show=show or "")


def button(parent, text, command, accent=False):
    return tk.Button(parent, text=text, command=command, relief="flat",
                     bg=ACCENT if accent else CARD,
                     fg="#181a26" if accent else INK,
                     activebackground="#f2b95e" if accent else "#2e324e",
                     font=("Segoe UI", 11, "bold"), padx=14, pady=7,
                     cursor="hand2")


def chart(parent, totals, title):
    """Category pie chart. matplotlib na ho toh simple bar chart."""
    frame = tk.Frame(parent, bg=BG, width=370)
    frame.pack(side="right", fill="y", padx=10)
    frame.pack_propagate(False)
    label(frame, title, 12, bold=True).pack(pady=(6, 2))
    if not totals:
        label(frame, "No expenses yet", colour=MUTED).pack(pady=20)
        return
    if HAS_MATPLOTLIB:
        fig = Figure(figsize=(3.6, 3.2), dpi=100)
        fig.patch.set_facecolor(BG)
        ax = fig.add_subplot(111)
        ax.pie([t for _, t in totals], labels=[c for c, _ in totals],
               autopct="%1.0f%%", radius=0.82,
               textprops={"color": INK, "fontsize": 8})
        fig.subplots_adjust(left=0.08, right=0.92, top=0.92, bottom=0.08)
        canvas = FigureCanvasTkAgg(fig, master=frame)
        canvas.draw()
        canvas.get_tk_widget().configure(bg=BG, highlightthickness=0)
        canvas.get_tk_widget().pack(fill="both", expand=True)
    else:
        canvas = tk.Canvas(frame, bg=BG, highlightthickness=0,
                           width=340, height=300)
        canvas.pack(fill="both", expand=True)
        top = max(t for _, t in totals)
        y = 20
        for name, total in totals:
            canvas.create_text(10, y + 8, anchor="w", fill=INK, text=name,
                               font=("Segoe UI", 10))
            canvas.create_rectangle(110, y, 110 + 160 * total / top, y + 16,
                                    fill=ACCENT, outline="")
            canvas.create_text(115 + 160 * total / top, y + 8, anchor="w",
                               fill=MUTED, text=f"₹{total:,.0f}")
            y += 30
