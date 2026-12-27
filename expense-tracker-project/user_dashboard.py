"""user_dashboard.py — normal user ki screen (sirf apne expenses)."""

import csv
import os
import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk

import database
import theme

_filter = "All"   # category filter yaad rakhne ke liye


def build(parent, user, on_logout):
    for widget in parent.winfo_children():
        widget.destroy()

    def refresh():
        build(parent, user, on_logout)

    header = tk.Frame(parent, bg=theme.BG)
    header.pack(fill="x", padx=16, pady=12)
    theme.label(header, f"Welcome, {user['username']} 👋", 16,
                bold=True).pack(side="left")
    theme.button(header, "Logout", on_logout).pack(side="right")

    body = tk.Frame(parent, bg=theme.BG)
    body.pack(fill="both", expand=True)
    left = tk.Frame(body, bg=theme.BG)
    left.pack(side="left", fill="both", expand=True, padx=(16, 0))

    # ---- add expense form ----
    form = tk.Frame(left, bg=theme.BG)
    form.pack(fill="x", pady=(0, 10))
    theme.label(form, "Amount ₹").grid(row=0, column=0, sticky="w")
    amount = theme.entry(form)
    amount.grid(row=1, column=0, padx=(0, 8), ipady=5)
    theme.label(form, "Category").grid(row=0, column=1, sticky="w")
    category = ttk.Combobox(form, values=database.CATEGORIES,
                            state="readonly", width=14)
    category.set("Food")
    category.grid(row=1, column=1, padx=(0, 8))
    theme.label(form, "Date").grid(row=0, column=2, sticky="w")
    when = theme.entry(form)
    when.insert(0, date.today().isoformat())
    when.grid(row=1, column=2, padx=(0, 8), ipady=5)
    theme.label(form, "Note").grid(row=0, column=3, sticky="w")
    note = theme.entry(form)
    note.grid(row=1, column=3, padx=(0, 8), ipady=5)

    def add():
        try:
            value = float(amount.get())
            if value <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Amount", "Sahi amount daalo, "
                                             "jaise 250 ya 99.50")
            return
        database.add_expense(user["id"], value, category.get(),
                             note.get().strip(),
                             when.get().strip() or date.today().isoformat())
        refresh()

    theme.button(form, "➕ Add Expense", add, accent=True).grid(row=1, column=4)

    # ---- category filter ----
    filter_row = tk.Frame(left, bg=theme.BG)
    filter_row.pack(fill="x", pady=(0, 6))
    theme.label(filter_row, "Filter:").pack(side="left", padx=(0, 6))
    filt = ttk.Combobox(filter_row, values=["All"] + database.CATEGORIES,
                        state="readonly", width=14)
    filt.set(_filter)
    filt.pack(side="left")

    def on_filter(_event):
        global _filter
        _filter = filt.get()
        refresh()

    filt.bind("<<ComboboxSelected>>", on_filter)

    # ---- expenses table ----
    expenses = database.user_expenses(user["id"], _filter)
    tree = ttk.Treeview(left, columns=("date", "category", "note", "amount"),
                        show="headings", height=13)
    for col, title, width in [("date", "Date", 100),
                              ("category", "Category", 110),
                              ("note", "Note", 220),
                              ("amount", "Amount ₹", 100)]:
        tree.heading(col, text=title)
        tree.column(col, width=width)
    for e in expenses:
        tree.insert("", "end", iid=e["id"],
                    values=(e["date"], e["category"], e["note"],
                            f"{e['amount']:,.2f}"))
    tree.pack(fill="both", expand=True)

    # ---- totals + buttons ----
    all_expenses = database.user_expenses(user["id"])
    total = sum(e["amount"] for e in all_expenses)
    month = date.today().isoformat()[:7]
    month_total = sum(e["amount"] for e in all_expenses
                      if e["date"].startswith(month))
    foot = tk.Frame(left, bg=theme.BG)
    foot.pack(fill="x", pady=10)
    theme.label(foot, f"Total spent: ₹{total:,.2f}    •    "
                      f"This month: ₹{month_total:,.2f}",
                12, bold=True).pack(side="left")

    def delete_selected():
        picked = tree.selection()
        if not picked:
            messagebox.showinfo("Delete", "Pehle ek expense select karo.")
            return
        if messagebox.askyesno("Delete", "Ye expense delete kar dun?"):
            database.delete_expense(int(picked[0]))
            refresh()

    def export_csv():
        path = os.path.join(database.BASE_DIR,
                            f"{user['username']}_expenses.csv")
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Date", "Category", "Note", "Amount"])
            for e in all_expenses:
                writer.writerow([e["date"], e["category"], e["note"],
                                 e["amount"]])
        messagebox.showinfo("Export", f"CSV save ho gaya:\n{path}")

    theme.button(foot, "🗑 Delete", delete_selected).pack(side="right", padx=4)
    theme.button(foot, "⬇ Export CSV", export_csv).pack(side="right")

    theme.chart(body, database.category_totals(user["id"]),
                "Category-wise kharcha")
