"""login.py — Login page (User login alag, Admin login alag, Register)."""

import tkinter as tk
from tkinter import messagebox

import database
import theme


def build(parent, on_login):
    """Login screen banao. Login safal ho toh on_login(user) call hota hai."""
    box = tk.Frame(parent, bg=theme.BG)
    box.place(relx=0.5, rely=0.5, anchor="center")
    theme.label(box, "💰 Expense Tracker", 24, bold=True).pack(pady=(0, 4))
    theme.label(box, "User login / Admin login — dono alag",
                colour=theme.MUTED).pack(pady=(0, 18))

    theme.label(box, "Username").pack(anchor="w")
    username = theme.entry(box)
    username.pack(ipady=6, pady=(2, 10), fill="x")
    theme.label(box, "Password").pack(anchor="w")
    password = theme.entry(box, show="*")
    password.pack(ipady=6, pady=(2, 16), fill="x")

    def do_login(role):
        user = database.check_login(username.get().strip(),
                                    password.get(), role)
        if not user:
            messagebox.showerror(
                "Login failed",
                f"Galat username/password, ya ye {role} account nahi hai.")
            return
        on_login(user)

    def do_register():
        name, pwd = username.get().strip(), password.get()
        if len(name) < 3 or len(pwd) < 4:
            messagebox.showwarning(
                "Register", "Username kam se kam 3 aur password 4 "
                            "characters ka rakho.")
            return
        if database.register_user(name, pwd):
            messagebox.showinfo("Register",
                                "Account ban gaya!  User Login .")
        else:
            messagebox.showerror("Register", "Alredy exists.")

    row = tk.Frame(box, bg=theme.BG)
    row.pack()
    theme.button(row, "👤 User Login", lambda: do_login("user"),
                 accent=True).pack(side="left", padx=4)
    theme.button(row, "🛡️ Admin Login", lambda: do_login("admin")
                 ).pack(side="left", padx=4)
    theme.button(row, "Register", do_register).pack(side="left", padx=4)
    
    username.focus_set()
