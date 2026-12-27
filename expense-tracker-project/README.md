# Expense Tracker — Python GUI Project

## Files (sab alag-alag)
| File | Kaam |
|---|---|
| `main.py` | App yahin se start hota hai |
| `login.py` | Login page — user login alag, admin login alag, Register |
| `user_dashboard.py` | Normal user ki screen (sirf apne expenses) |
| `admin_dashboard.py` | Admin ki screen (sab users, sab expenses) |
| `database.py` | Data save/load — sqlite3, `expense_tracker.db` |
| `theme.py` | Colours, widgets, pie chart |

## Libraries
`tkinter` (GUI), `sqlite3` (database), `hashlib` (password),
`csv` (export) — sab built-in. Chart ke liye `matplotlib` (optional).

## Run
```
pip install matplotlib
python main.py
```
Mac par `python3 main.py`. Saari `.py` files ek hi folder mein rakho.

## Default logins
- Admin: `admin` / `admin123` — sabke expenses dekh sakta hai
- Demo user: `demo` / `demo123`
- Naya user login screen se Register karke ban sakta hai
  (register se sirf normal user banta hai, admin nahi)

Data `expense_tracker.db` mein save rehta hai — pehli baar chalane par
ye file apne aap ban jaati hai, delete mat karna warna data ud jayega.
