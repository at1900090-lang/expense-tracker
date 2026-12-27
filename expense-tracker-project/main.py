print("Expense Tracker start ho raha hai...", flush=True)

import tkinter as tk

import admin_dashboard
import database
import login
import theme
import user_dashboard


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Expense Tracker")
        self.geometry("1150x680")
        self.configure(bg=theme.BG)
        theme.apply_style(self)
        self.show_login()
        self.lift()
        self.attributes("-topmost", True)
        self.after(600, lambda: self.attributes("-topmost", False))
        print("Window khul gayi hai.", flush=True)

    def clear(self):
        for widget in self.winfo_children():
            widget.destroy()

    def show_login(self):
        self.clear()
        login.build(self, self.on_login)

    def on_login(self, user):
        self.clear()
        if user["role"] == "admin":
            admin_dashboard.build(self, user, self.show_login)
        else:
            user_dashboard.build(self, user, self.show_login)


if __name__ == "__main__":
    database.init_db()
    print(f"Data file: {database.DB_PATH}", flush=True)
    app = App()
    app.mainloop()
