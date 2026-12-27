"""admin_dashboard.py — admin ki screen (sab users, sab expenses)."""

import tkinter as tk
from tkinter import messagebox, ttk

import database
import theme


def build(parent, user, on_logout):
    for widget in parent.winfo_children():
        widget.destroy()

    def refresh():
        build(parent, user, on_logout)

    header = tk.Frame(parent, bg=theme.BG)
    header.pack(fill="x", padx=16, pady=12)
    theme.label(header, "🛡️ Admin Dashboard — All information", 16,
                bold=True).pack(side="left")
    theme.button(header, "Logout", on_logout).pack(side="right")

    users = database.admin_all_users()
    expenses = database.admin_all_expenses()
    stats = tk.Frame(parent, bg=theme.BG)
    stats.pack(fill="x", padx=16)
    theme.label(stats,
                f"Total users: {len(users)}    •    "
                f"Total expenses: {len(expenses)}    •    "
                f"Grand total: ₹{sum(e['amount'] for e in expenses):,.2f}",
                12, bold=True).pack(anchor="w", pady=(0, 8))

    body = tk.Frame(parent, bg=theme.BG)
    body.pack(fill="both", expand=True)
    left = tk.Frame(body, bg=theme.BG)
    left.pack(side="left", fill="both", expand=True, padx=(16, 0))

    # ---- all users table ----
    theme.label(left, "All Users", 12, bold=True).pack(anchor="w")
    user_tree = ttk.Treeview(left, columns=("id", "username", "role",
                                            "count", "total"),
                             show="headings", height=6)
    for col, title, width in [("id", "ID", 40), ("username", "Username", 130),
                              ("role", "Role", 80), ("count", "Expenses", 80),
                              ("total", "Total ₹", 110)]:
        user_tree.heading(col, text=title)
        user_tree.column(col, width=width)
    for u in users:
        user_tree.insert("", "end", iid=u["id"],
                         values=(u["id"], u["username"], u["role"],
                                 u["expense_count"],
                                 f"{u['total_spent']:,.2f}"))
    user_tree.pack(fill="x", pady=(4, 10))

    # ---- all expenses table ----
    theme.label(left, "All Expenses (sab users ke)", 12,
                bold=True).pack(anchor="w")
    exp_tree = ttk.Treeview(left, columns=("date", "user", "category",
                                           "note", "amount"),
                            show="headings", height=10)
    for col, title, width in [("date", "Date", 90), ("user", "User", 100),
                              ("category", "Category", 100),
                              ("note", "Note", 180), ("amount", "Amount ₹", 90)]:
        exp_tree.heading(col, text=title)
        exp_tree.column(col, width=width)
    for e in expenses:
        exp_tree.insert("", "end", iid=e["id"],
                        values=(e["date"], e["username"], e["category"],
                                e["note"], f"{e['amount']:,.2f}"))
    exp_tree.pack(fill="both", expand=True)

    foot = tk.Frame(left, bg=theme.BG)
    foot.pack(fill="x", pady=10)

    def delete_user():
        picked = user_tree.selection()
        if not picked:
            messagebox.showinfo("Admin", ".")
            return
        if messagebox.askyesno("Admin", "Users all expenses "
                                        "delete ?"):
            database.admin_delete_user(int(picked[0]))
            refresh()

    def delete_exp():
        picked = exp_tree.selection()
        if not picked:
            messagebox.showinfo("Admin", "select one expense.")
            return
        if messagebox.askyesno("Admin", "delete confirm?"):
            database.delete_expense(int(picked[0]))
            refresh()

    theme.button(foot, " Delete User", delete_user).pack(side="left", padx=4)
    theme.button(foot, " Delete Expense", delete_exp).pack(side="left")

    theme.chart(body, database.category_totals(),
                "all users ke expenses category-wise")
