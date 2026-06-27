"""
employee.py  —  SEMAS
All original functions preserved exactly.
Only delete_employee() is changed: adds a proper working
confirmation dialog before deleting.
"""

from tkinter import messagebox, END, Toplevel, Frame, Label, Button
from database import connect_db

ACCENT   = "#18326C"
BTN_ADD  = "#16A34A"
BTN_DEL  = "#DC2626"
T_WHITE  = "#FFFFFF"
T_DARK   = "#0F172A"
T_MID    = "#475569"
BORDER   = "#E2E8F0"
BG_WHITE = "#FFFFFF"
BG_MAIN  = "#F1F5F9"

def _darken(c):
    r=max(0,int(c[1:3],16)-25); g=max(0,int(c[3:5],16)-25); b=max(0,int(c[5:7],16)-25)
    return f"#{r:02x}{g:02x}{b:02x}"


# ==========================
# SHOW EMPLOYEES
# ==========================
def show_employees(employee_table):
    for row in employee_table.get_children():
        employee_table.delete(row)
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM employees")
    records = cursor.fetchall()
    for i, record in enumerate(records):
        tag = "even" if i % 2 == 0 else "odd"
        employee_table.insert("", END, values=record, tags=(tag,))
    conn.close()


# ==========================
# ADD EMPLOYEE
# ==========================
def add_employee(name_entry, email_entry, department_entry,
                 salary_entry, employee_table):
    name       = name_entry.get()
    email      = email_entry.get()
    department = department_entry.get()
    salary     = salary_entry.get()

    if name == "" or email == "":
        messagebox.showerror("Error", "Please fill all required fields")
        return

    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO employees(name,email,department,salary) VALUES(%s,%s,%s,%s)",
        (name, email, department, salary)
    )
    conn.commit()
    conn.close()

    show_employees(employee_table)
    messagebox.showinfo("Success", "Employee Added Successfully")

    name_entry.delete(0, END)
    email_entry.delete(0, END)
    department_entry.delete(0, END)
    salary_entry.delete(0, END)


# ==========================
# DELETE EMPLOYEE
# Fixed: proper confirmation dialog instead of empty red box
# ==========================
def delete_employee(employee_table):
    selected = employee_table.focus()
    if not selected:
        messagebox.showerror("Error", "Please select an employee")
        return

    values      = employee_table.item(selected, "values")
    employee_id = values[0]
    emp_name    = values[1]
    emp_dept    = values[3]

    # ── Confirmation popup ──────────────────────────────────────
    win = Toplevel()
    win.title("Confirm Delete")
    win.resizable(False, False)
    win.configure(bg=BG_MAIN)
    win.grab_set()

    # Centre on screen
    win.update_idletasks()
    sw = win.winfo_screenwidth()
    sh = win.winfo_screenheight()
    win.geometry(f"420x300+{(sw-420)//2}+{(sh-300)//2}")

    # Top bar
    topbar = Frame(win, bg=ACCENT, height=50)
    topbar.pack(fill="x")
    topbar.pack_propagate(False)
    Frame(topbar, bg=BTN_DEL, width=5).pack(side="left", fill="y")
    Label(topbar, text="  🗑️  Confirm Delete",
          bg=ACCENT, fg=T_WHITE,
          font=("Segoe UI", 12, "bold")).pack(side="left", padx=10)

    # Divider
    Frame(win, bg=BORDER, height=1).pack(fill="x")

    # Warning message (plain Labels — no nested Frame sizing issues)
    Label(win, text="⚠️  Are you sure you want to delete?",
          bg=BG_MAIN, fg=BTN_DEL,
          font=("Segoe UI", 10, "bold")).pack(pady=(20, 4))

    Label(win, text=f"Name :  {emp_name}",
          bg=BG_MAIN, fg=T_DARK,
          font=("Segoe UI", 11, "bold")).pack()

    Label(win, text=f"Dept :  {emp_dept}   |   ID : {employee_id}",
          bg=BG_MAIN, fg=T_MID,
          font=("Segoe UI", 9)).pack(pady=(2, 0))

    Label(win, text="This action cannot be undone.",
          bg=BG_MAIN, fg=BTN_DEL,
          font=("Segoe UI", 9, "italic")).pack(pady=(10, 0))

    # Divider
    Frame(win, bg=BORDER, height=1).pack(fill="x", padx=20, pady=14)

    # Buttons
    btn_row = Frame(win, bg=BG_MAIN)
    btn_row.pack()

    def _confirm():
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM employees WHERE employee_id=%s", (employee_id,)
        )
        conn.commit()
        conn.close()
        show_employees(employee_table)
        win.destroy()
        messagebox.showinfo("Deleted", f"{emp_name} has been removed.")

    def _btn(parent, text, bg, cmd):
        b = Button(parent, text=text, bg=bg, fg=T_WHITE,
                   activebackground=_darken(bg), activeforeground=T_WHITE,
                   font=("Segoe UI", 10, "bold"), relief="flat",
                   cursor="hand2", padx=20, pady=8, command=cmd)
        b.bind("<Enter>", lambda e: b.config(bg=_darken(bg)))
        b.bind("<Leave>", lambda e: b.config(bg=bg))
        return b

    _btn(btn_row, "🗑️  Yes, Delete", BTN_DEL, _confirm).pack(side="left", padx=(0,10))
    _btn(btn_row, "✖  Cancel",       ACCENT,  win.destroy).pack(side="left")

    # Status bar
    sb = Frame(win, bg=ACCENT, height=24)
    sb.pack(side="bottom", fill="x")
    sb.pack_propagate(False)
    Label(sb, text="  SEMAS  ·  Employee Module  ·  MahakTech Educa ⚡",
          bg=ACCENT, fg="#BFDBFE",
          font=("Segoe UI", 8)).pack(side="left", padx=8)


# ==========================
# UPDATE EMPLOYEE
# ==========================
def update_employee(name_entry, email_entry, department_entry,
                    salary_entry, employee_table):
    selected = employee_table.focus()
    if not selected:
        messagebox.showerror("Error", "Please select an employee")
        return

    values      = employee_table.item(selected, "values")
    employee_id = values[0]

    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        """UPDATE employees
           SET name=%s, email=%s, department=%s, salary=%s
           WHERE employee_id=%s""",
        (name_entry.get(), email_entry.get(),
         department_entry.get(), salary_entry.get(), employee_id)
    )
    conn.commit()
    conn.close()

    show_employees(employee_table)
    messagebox.showinfo("Success", "Employee Updated Successfully")


# ==========================
# SEARCH EMPLOYEE
# ==========================
def search_employee(search_entry, employee_table):
    search_text = search_entry.get()
    for row in employee_table.get_children():
        employee_table.delete(row)
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM employees WHERE name LIKE %s",
        ("%" + search_text + "%",)
    )
    records = cursor.fetchall()
    for i, record in enumerate(records):
        tag = "even" if i % 2 == 0 else "odd"
        employee_table.insert("", END, values=record, tags=(tag,))
    conn.close()