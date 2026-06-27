from tkinter import *
from tkinter import ttk, messagebox, simpledialog
from login import create_login

from employee import (
    add_employee, delete_employee,
    update_employee, show_employees, search_employee
)
from attendance import mark_attendance, view_attendance
from report import (
    generate_all_employee_report,
    generate_employee_report,
    generate_payslip
)
from analytics import analytics_dashboard

# ─────────────────────────────────────────────
#  COLOR PALETTE
# ─────────────────────────────────────────────
BG_MAIN    = "#F1F5F9"
BG_SIDEBAR = "#18326C"
BG_TOPBAR  = "#FFFFFF"
BG_CARD    = "#FFFFFF"
BG_INPUT   = "#F8FAFC"
BG_TABLE   = "#FFFFFF"

ACCENT     = "#18326C"
ACCENT_LT  = "#2563EB"
BTN_ADD    = "#16A34A"
BTN_DEL    = "#DC2626"
BTN_UPD    = "#D97706"
BTN_ATT    = "#7C3AED"
BTN_REP    = "#0891B2"
BTN_ANA    = "#DB2777"

TEXT_DARK  = "#0F172A"
TEXT_MID   = "#475569"
TEXT_LIGHT = "#94A3B8"
TEXT_WHITE = "#FFFFFF"
BORDER     = "#E2E8F0"
ROW_ALT    = "#F8FAFC"

# ─────────────────────────────────────────────
#  ADMIN CREDENTIALS (in-memory, editable)
# ─────────────────────────────────────────────
admin_credentials = {"username": "admin", "password": "admin123"}

# ─────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────
def _darken(hex_color):
    r = max(0, int(hex_color[1:3], 16) - 25)
    g = max(0, int(hex_color[3:5], 16) - 25)
    b = max(0, int(hex_color[5:7], 16) - 25)
    return f"#{r:02x}{g:02x}{b:02x}"

def make_btn(parent, text, color, cmd, w=18):
    b = Button(parent, text=text, bg=color, fg=TEXT_WHITE,
               activebackground=color, activeforeground=TEXT_WHITE,
               font=("Segoe UI", 9, "bold"), relief="flat",
               cursor="hand2", width=w, command=cmd)
    b.bind("<Enter>", lambda e: b.config(bg=_darken(color)))
    b.bind("<Leave>", lambda e: b.config(bg=color))
    return b

def make_label_entry(parent, label_text, row, col=0):
    Label(parent, text=label_text, bg=BG_CARD, fg=TEXT_MID,
          font=("Segoe UI", 9, "bold")).grid(
        row=row, column=col, sticky="w", padx=(0, 8), pady=(8, 2))
    entry = Entry(parent, font=("Segoe UI", 10), relief="flat",
                  bg=BG_INPUT, fg=TEXT_DARK, insertbackground=ACCENT,
                  highlightthickness=1, highlightbackground=BORDER,
                  highlightcolor=ACCENT)
    entry.grid(row=row+1, column=col, sticky="ew", ipady=6, padx=(0, 8))
    return entry

def section_label(parent, text):
    f = Frame(parent, bg=BG_CARD)
    f.pack(fill="x", pady=(14, 4))
    Label(f, text=text, bg=BG_CARD, fg=ACCENT,
          font=("Segoe UI", 9, "bold")).pack(side="left")
    Frame(f, bg=BORDER, height=1).pack(
        side="left", fill="x", expand=True, padx=(8, 0), pady=6)

def select_employee(event):
    selected = employee_table.focus()
    values = employee_table.item(selected, "values")
    if values:
        for e, v in zip(
            [name_entry, email_entry, department_entry, salary_entry],
            [values[1], values[2], values[3], values[4]]
        ):
            e.delete(0, END)
            e.insert(0, v)
        status_var.set(
            f"  Selected: {values[1]}  |  Dept: {values[3]}  |  Salary: ₹{values[4]}")

# ─────────────────────────────────────────────────────────────────
#  ADMIN PANEL  (change username / password)
# ─────────────────────────────────────────────────────────────────
def open_admin_panel():
    win = Toplevel(root)
    win.title("Admin Settings")
    win.resizable(False, False)
    win.configure(bg=BG_MAIN)
    win.grab_set()
    win.update_idletasks()
    sw, sh = win.winfo_screenwidth(), win.winfo_screenheight()
    win.geometry(f"420x420+{(sw-420)//2}+{(sh-420)//2}")

    # Top bar
    topbar = Frame(win, bg=ACCENT, height=50)
    topbar.pack(fill="x")
    topbar.pack_propagate(False)
    Frame(topbar, bg=BTN_UPD, width=5).pack(side="left", fill="y")
    Label(topbar, text="  ⚙️  Admin Settings",
          bg=ACCENT, fg=TEXT_WHITE,
          font=("Segoe UI", 12, "bold")).pack(side="left", padx=10)

    Frame(win, bg=BORDER, height=1).pack(fill="x")

    Label(win, text="Change Admin Credentials",
          bg=BG_MAIN, fg=TEXT_DARK,
          font=("Segoe UI", 11, "bold")).pack(pady=(18, 4))
    Label(win, text="Update the username and password used to log in.",
          bg=BG_MAIN, fg=TEXT_MID,
          font=("Segoe UI", 9)).pack()

    Frame(win, bg=BORDER, height=1).pack(fill="x", padx=24, pady=12)

    form = Frame(win, bg=BG_MAIN, padx=30)
    form.pack(fill="x")

    def lbl(text):
        Label(form, text=text, bg=BG_MAIN, fg=TEXT_MID,
              font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(10, 2))

    def ent(show=None):
        kw = dict(font=("Segoe UI", 11), relief="flat", bg=BG_CARD,
                  fg=TEXT_DARK, insertbackground=ACCENT,
                  highlightthickness=1, highlightbackground=BORDER,
                  highlightcolor=ACCENT)
        if show:
            kw["show"] = show
        e = Entry(form, **kw)
        e.pack(fill="x", ipady=7)
        return e

    lbl("New Username")
    new_user = ent()
    new_user.insert(0, admin_credentials["username"])

    lbl("New Password")
    new_pass = ent(show="*")

    lbl("Confirm Password")
    confirm_pass = ent(show="*")

    msg_var = StringVar()
    msg_lbl = Label(win, textvariable=msg_var, bg=BG_MAIN,
                    font=("Segoe UI", 9))
    msg_lbl.pack(pady=(8, 0))

    def _save():
        u = new_user.get().strip()
        p = new_pass.get()
        c = confirm_pass.get()
        if not u:
            msg_var.set("❌  Username cannot be empty.")
            msg_lbl.config(fg=BTN_DEL)
            return
        if not p:
            msg_var.set("❌  Password cannot be empty.")
            msg_lbl.config(fg=BTN_DEL)
            return
        if p != c:
            msg_var.set("❌  Passwords do not match.")
            msg_lbl.config(fg=BTN_DEL)
            return
        admin_credentials["username"] = u
        admin_credentials["password"] = p
        # Update login.py's runtime credentials too
        import login as _login
        _login.ADMIN_USER = u
        _login.ADMIN_PASS = p
        # Update topbar label
        admin_label.config(text=f"👤  {u}  ▾")
        msg_var.set("✅  Credentials updated successfully!")
        msg_lbl.config(fg=BTN_ADD)
        win.after(1200, win.destroy)

    Frame(win, bg=BORDER, height=1).pack(fill="x", padx=24, pady=(12, 0))
    btn_row = Frame(win, bg=BG_MAIN, pady=12)
    btn_row.pack()

    def _pill(parent, text, bg, cmd):
        b = Button(parent, text=text, bg=bg, fg=TEXT_WHITE,
                   activebackground=_darken(bg), activeforeground=TEXT_WHITE,
                   font=("Segoe UI", 10, "bold"), relief="flat",
                   cursor="hand2", padx=20, pady=8, command=cmd)
        b.bind("<Enter>", lambda e: b.config(bg=_darken(bg)))
        b.bind("<Leave>", lambda e: b.config(bg=bg))
        return b

    _pill(btn_row, "💾  Save Changes", BTN_ADD, _save).pack(side="left", padx=(0, 10))
    _pill(btn_row, "✖  Cancel",        ACCENT,  win.destroy).pack(side="left")

    sb = Frame(win, bg=ACCENT, height=24)
    sb.pack(side="bottom", fill="x")
    sb.pack_propagate(False)
    Label(sb, text="  SEMAS  ·  Admin Module  ·  Saniya Parihar ⚡",
          bg=ACCENT, fg="#BFDBFE", font=("Segoe UI", 8)).pack(side="left", padx=8)


# ─────────────────────────────────────────────────────────────────
#  ABOUT / HELP
# ─────────────────────────────────────────────────────────────────
def open_about():
    win = Toplevel(root)
    win.title("About & Help — SEMAS")
    win.resizable(False, False)
    win.configure(bg=BG_MAIN)
    win.grab_set()
    win.update_idletasks()
    sw, sh = win.winfo_screenwidth(), win.winfo_screenheight()
    win.geometry(f"600x640+{(sw-600)//2}+{(sh-640)//2}")

    # Top bar
    topbar = Frame(win, bg=ACCENT, height=50)
    topbar.pack(fill="x")
    topbar.pack_propagate(False)
    Frame(topbar, bg=BTN_REP, width=5).pack(side="left", fill="y")
    Label(topbar, text="  ℹ️  About & Help — SEMAS",
          bg=ACCENT, fg=TEXT_WHITE,
          font=("Segoe UI", 12, "bold")).pack(side="left", padx=10)

    Frame(win, bg=BORDER, height=1).pack(fill="x")

    # Scrollable content
    canvas = Canvas(win, bg=BG_MAIN, highlightthickness=0)
    scrollbar = ttk.Scrollbar(win, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)

    inner = Frame(canvas, bg=BG_MAIN)
    inner_id = canvas.create_window((0, 0), window=inner, anchor="nw")

    def _on_resize(event):
        canvas.itemconfig(inner_id, width=event.width)
    canvas.bind("<Configure>", _on_resize)
    inner.bind("<Configure>",
               lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

    def _bind_scroll(widget):
        widget.bind("<MouseWheel>",
                    lambda e: canvas.yview_scroll(-1*(e.delta//120), "units"))
    _bind_scroll(canvas)
    _bind_scroll(inner)

    pad = Frame(inner, bg=BG_MAIN, padx=28)
    pad.pack(fill="both", expand=True)

    def heading(text, color=ACCENT):
        Frame(pad, bg=color, height=3).pack(fill="x", pady=(18, 4))
        Label(pad, text=text, bg=BG_MAIN, fg=color,
              font=("Segoe UI", 12, "bold")).pack(anchor="w")

    def body(text):
        Label(pad, text=text, bg=BG_MAIN, fg=TEXT_MID,
              font=("Segoe UI", 10), justify="left",
              wraplength=520).pack(anchor="w", pady=(2, 0))

    def item(icon, title, desc):
        row = Frame(pad, bg=BG_CARD,
                    highlightbackground=BORDER, highlightthickness=1)
        row.pack(fill="x", pady=3)
        Label(row, text=icon, bg=BG_CARD,
              font=("Segoe UI", 16), width=3).pack(side="left", padx=(8, 0), pady=8)
        right = Frame(row, bg=BG_CARD, pady=8)
        right.pack(side="left", padx=8, fill="x", expand=True)
        Label(right, text=title, bg=BG_CARD, fg=TEXT_DARK,
              font=("Segoe UI", 10, "bold")).pack(anchor="w")
        Label(right, text=desc, bg=BG_CARD, fg=TEXT_MID,
              font=("Segoe UI", 9), wraplength=430,
              justify="left").pack(anchor="w")
        _bind_scroll(row)
        _bind_scroll(right)

    # ── Content ──────────────────────────────────────────────────
    Label(pad, text="⚡ SEMAS", bg=BG_MAIN, fg=ACCENT,
          font=("Segoe UI", 20, "bold")).pack(anchor="w", pady=(18, 0))
    Label(pad, text="Smart Employee Management & Analytics System",
          bg=BG_MAIN, fg=TEXT_MID,
          font=("Segoe UI", 10)).pack(anchor="w")
    Label(pad, text="Version 1.0  ·  Saniya Parihar  ·  2025",
          bg=BG_MAIN, fg=TEXT_LIGHT,
          font=("Segoe UI", 9)).pack(anchor="w", pady=(2, 0))

    heading("📌  What is SEMAS?")
    body("SEMAS is a desktop HR management application built with Python, Tkinter, and MySQL. "
         "It replaces manual paperwork with a fast, reliable digital system for managing employees, "
         "tracking attendance, processing payroll, and analysing workforce data — all in one place.")

    heading("🧩  Modules & How to Use Them", BLUE := "#2563EB")

    item("👥", "Employee Management",
         "Add, update, delete, and search employee records. Click any row in the table to "
         "load their details into the form. Fill in the fields and use the action buttons on the left.")

    item("✅", "Mark Attendance",
         "Select an employee from the table, then click 'Mark Attendance' in the sidebar or "
         "top bar. A popup will confirm the date and mark them as Present for today.")

    item("📋", "View Attendance",
         "Opens the Attendance window with two tabs — 'Today's Status' shows every employee "
         "with Present/Absent for today. 'All Logs' shows full history. Use the filter box to "
         "search by name. The list auto-refreshes every 15 seconds.")

    item("📄", "Reports",
         "Generate CSV reports for all employees, a selected employee, or a payslip. "
         "Reports are saved to your chosen folder and can be opened in Excel.")

    item("📊", "Analytics Dashboard",
         "Opens live bar and pie charts showing department headcount and salary distribution. "
         "Charts refresh automatically every 5 seconds from the database.")

    item("⚙️", "Admin Settings",
         "Click your name in the top-right corner to change the admin username and password. "
         "Changes take effect immediately without restarting the app.")

    heading("💡  Tips", "#D97706")
    body("• Always select a row in the table before clicking Update, Delete, or Mark Attendance.\n"
         "• Use 'Show All Employees' after searching to reset the table.\n"
         "• The status bar at the bottom always shows which employee is selected.\n"
         "• Press Enter on the login screen to log in quickly.\n"
         "• Attendance auto-refreshes — no need to close and reopen the window.")


    Label(pad, text="", bg=BG_MAIN).pack(pady=8)

    # Status bar
    sb = Frame(win, bg=ACCENT, height=24)
    sb.pack(side="bottom", fill="x")
    sb.pack_propagate(False)
    Label(sb, text="  SEMAS  ·  About & Help  ·  MahakTech Educa ⚡",
          bg=ACCENT, fg="#BFDBFE", font=("Segoe UI", 8)).pack(side="left", padx=8)


# ─────────────────────────────────────────────
#  ROOT WINDOW
# ─────────────────────────────────────────────
root = Tk()
root.withdraw()
root.title("Smart Employee Management & Analytics System")
root.configure(bg=BG_MAIN)

# ─────────────────────────────────────────────
#  TREEVIEW STYLE
# ─────────────────────────────────────────────
style = ttk.Style()
style.theme_use("clam")
style.configure("Treeview",
    background=BG_TABLE, foreground=TEXT_DARK,
    rowheight=32, fieldbackground=BG_TABLE,
    borderwidth=0, font=("Segoe UI", 10))
style.configure("Treeview.Heading",
    background=ACCENT, foreground=TEXT_WHITE,
    font=("Segoe UI", 10, "bold"), relief="flat", padding=6)
style.map("Treeview",
    background=[("selected", ACCENT_LT)],
    foreground=[("selected", TEXT_WHITE)])
style.configure("Vertical.TScrollbar",
    background=BORDER, troughcolor=BG_MAIN,
    borderwidth=0, arrowsize=12)

# ─────────────────────────────────────────────
#  TOP BAR
# ─────────────────────────────────────────────
topbar = Frame(root, bg=BG_TOPBAR, height=56)
topbar.pack(side=TOP, fill=X)
topbar.pack_propagate(False)

Frame(topbar, bg=ACCENT, width=6).pack(side=LEFT, fill=Y)

Label(topbar, text="⚡ Smart Employee Management & Analytics System",
      bg=BG_TOPBAR, fg=TEXT_DARK,
      font=("Segoe UI", 13, "bold")).pack(side=LEFT, padx=20)

# ── Admin dropdown area (right side of topbar) ────────────────
admin_frame = Frame(topbar, bg=BG_TOPBAR, cursor="hand2")
admin_frame.pack(side=RIGHT, padx=16)

admin_label = Label(admin_frame,
                    text=f"👤  {admin_credentials['username']}  ▾",
                    bg=BG_TOPBAR, fg=TEXT_MID,
                    font=("Segoe UI", 10), cursor="hand2")
admin_label.pack(side=LEFT, pady=16)

# Dropdown menu on click
admin_menu = Menu(root, tearoff=0, font=("Segoe UI", 10),
                  bg=BG_CARD, fg=TEXT_DARK,
                  activebackground=ACCENT, activeforeground=TEXT_WHITE,
                  relief="flat", bd=1)
admin_menu.add_command(label="⚙️  Admin Settings",  command=open_admin_panel)
admin_menu.add_separator()
admin_menu.add_command(label="ℹ️  About & Help",     command=open_about)
admin_menu.add_separator()
admin_menu.add_command(label="🚪  Logout",
                       command=lambda: (root.withdraw(),
                                        create_login(root, employee_table)))

def _show_admin_menu(event=None):
    x = admin_frame.winfo_rootx()
    y = admin_frame.winfo_rooty() + admin_frame.winfo_height()
    admin_menu.tk_popup(x, y)

admin_label.bind("<Button-1>", _show_admin_menu)
admin_frame.bind("<Button-1>", _show_admin_menu)

# Help button (always visible)
help_btn = Button(topbar, text="❓ Help", bg=BG_TOPBAR, fg=TEXT_MID,
                  activebackground=BG_MAIN, activeforeground=TEXT_DARK,
                  font=("Segoe UI", 9), relief="flat", cursor="hand2",
                  padx=8, pady=0, command=open_about)
help_btn.pack(side=RIGHT, padx=4)

Frame(root, bg=BORDER, height=1).pack(fill=X)

# ─────────────────────────────────────────────
#  MAIN BODY
# ─────────────────────────────────────────────
body = Frame(root, bg=BG_MAIN)
body.pack(fill=BOTH, expand=True)

# ─────────────────────────────────────────────
#  LEFT SIDEBAR
# ─────────────────────────────────────────────
sidebar = Frame(body, bg=BG_SIDEBAR, width=230)
sidebar.pack(side=LEFT, fill=Y)
sidebar.pack_propagate(False)

brand = Frame(sidebar, bg="#122558", pady=16)
brand.pack(fill=X)
Label(brand, text="⚡ SEMAS", bg="#122558", fg=TEXT_WHITE,
      font=("Segoe UI", 18, "bold")).pack()
Label(brand, text="Employee Analytics System", bg="#122558",
      fg="#93C5FD", font=("Segoe UI", 8)).pack()
Frame(sidebar, bg="#1e3d7a", height=1).pack(fill=X)

def nav_section(text):
    Label(sidebar, text=text, bg=BG_SIDEBAR, fg="#93C5FD",
          font=("Segoe UI", 8, "bold"), anchor="w",
          padx=20, pady=8).pack(fill=X, pady=(14, 2))

def nav_btn(icon, text, color, cmd):
    f = Frame(sidebar, bg=BG_SIDEBAR, cursor="hand2")
    f.pack(fill=X, pady=1)
    accent_bar = Frame(f, bg=color, width=4)
    accent_bar.pack(side=LEFT, fill=Y)
    inner = Frame(f, bg=BG_SIDEBAR, pady=10, padx=16)
    inner.pack(side=LEFT, fill=X, expand=True)
    lbl = Label(inner, text=f"{icon}  {text}", bg=BG_SIDEBAR,
                fg=TEXT_WHITE, font=("Segoe UI", 10), anchor="w")
    lbl.pack(anchor="w")
    for widget in (f, inner, lbl, accent_bar):
        widget.bind("<Button-1>", lambda e: cmd())
        widget.bind("<Enter>", lambda e, w=inner, l=lbl:
                    [w.config(bg="#1e3a7a"), l.config(bg="#1e3a7a")])
        widget.bind("<Leave>", lambda e, w=inner, l=lbl:
                    [w.config(bg=BG_SIDEBAR), l.config(bg=BG_SIDEBAR)])

nav_section("EMPLOYEES")
nav_btn("👥", "Show All Employees", BTN_ADD,
        lambda: show_employees(employee_table))
nav_btn("🔍", "Search Employee",    ACCENT_LT,
        lambda: search_employee(search_entry, employee_table))

nav_section("ATTENDANCE")
nav_btn("✅", "Mark Attendance", BTN_ATT,
        lambda: mark_attendance(employee_table))
nav_btn("📋", "View Attendance", BTN_REP, view_attendance)

nav_section("REPORTS")
nav_btn("📄", "All Employees Report", BTN_REP, generate_all_employee_report)
nav_btn("👤", "Selected Emp Report",  BTN_REP,
        lambda: generate_employee_report(employee_table))
nav_btn("💰", "Generate Payslip",     BTN_ADD,
        lambda: generate_payslip(employee_table))

nav_section("ANALYTICS")
nav_btn("📊", "Analytics Dashboard", BTN_ANA, analytics_dashboard)

Frame(sidebar, bg="#1e3d7a", height=1).pack(fill=X, side=BOTTOM)
Label(sidebar, text="MahakTech Educa © 2025", bg=BG_SIDEBAR,
      fg="#475569", font=("Segoe UI", 8)).pack(side=BOTTOM, pady=8)

# ─────────────────────────────────────────────
#  RIGHT CONTENT AREA
# ─────────────────────────────────────────────
content = Frame(body, bg=BG_MAIN)
content.pack(side=LEFT, fill=BOTH, expand=True)

page_hdr = Frame(content, bg=BG_MAIN, pady=16)
page_hdr.pack(fill=X, padx=24)
Label(page_hdr, text="Employee Management",
      bg=BG_MAIN, fg=TEXT_DARK,
      font=("Segoe UI", 16, "bold")).pack(side=LEFT)
Label(page_hdr, text="Add · Edit · Delete · Search employees",
      bg=BG_MAIN, fg=TEXT_LIGHT,
      font=("Segoe UI", 10)).pack(side=LEFT, padx=14, pady=4)

columns = Frame(content, bg=BG_MAIN)
columns.pack(fill=BOTH, expand=True, padx=24, pady=(0, 16))
columns.columnconfigure(0, weight=0)
columns.columnconfigure(1, weight=1)
columns.rowconfigure(0, weight=1)

# ── FORM PANEL ────────────────────────────────
form_card = Frame(columns, bg=BG_CARD,
                  highlightbackground=BORDER, highlightthickness=1,
                  width=280)
form_card.grid(row=0, column=0, sticky="NS", padx=(0, 16))
form_card.pack_propagate(False)
form_card.grid_propagate(False)

form_hdr = Frame(form_card, bg=ACCENT, pady=12)
form_hdr.pack(fill=X)
Label(form_hdr, text="👤  Employee Details",
      bg=ACCENT, fg=TEXT_WHITE,
      font=("Segoe UI", 11, "bold")).pack(padx=16, anchor="w")

fields_frame = Frame(form_card, bg=BG_CARD, padx=16)
fields_frame.pack(fill=X)
fields_frame.columnconfigure(0, weight=1)

name_entry       = make_label_entry(fields_frame, "Full Name",   0)
email_entry      = make_label_entry(fields_frame, "Email",       2)
department_entry = make_label_entry(fields_frame, "Department",  4)
salary_entry     = make_label_entry(fields_frame, "Salary (₹)", 6)

section_label(form_card, "  EMPLOYEE ACTIONS")
btn_grid = Frame(form_card, bg=BG_CARD, padx=16)
btn_grid.pack(fill=X, pady=(0, 8))

make_btn(btn_grid, "➕  Add Employee", BTN_ADD,
         lambda: add_employee(name_entry, email_entry,
                              department_entry, salary_entry,
                              employee_table), w=24
).pack(fill=X, pady=3, ipady=4)

make_btn(btn_grid, "✏️  Update Employee", BTN_UPD,
         lambda: update_employee(name_entry, email_entry,
                                 department_entry, salary_entry,
                                 employee_table), w=24
).pack(fill=X, pady=3, ipady=4)

make_btn(btn_grid, "🗑️  Delete Employee", BTN_DEL,
         lambda: delete_employee(employee_table), w=24
).pack(fill=X, pady=3, ipady=4)

section_label(form_card, "  SEARCH")
search_frame = Frame(form_card, bg=BG_CARD, padx=16)
search_frame.pack(fill=X)
search_frame.columnconfigure(0, weight=1)

Label(search_frame, text="Search by Name", bg=BG_CARD,
      fg=TEXT_MID, font=("Segoe UI", 9, "bold")).grid(
    row=0, column=0, sticky="w", pady=(4, 2))

search_entry = Entry(search_frame, font=("Segoe UI", 10),
                     relief="flat", bg=BG_INPUT, fg=TEXT_DARK,
                     insertbackground=ACCENT, highlightthickness=1,
                     highlightbackground=BORDER, highlightcolor=ACCENT)
search_entry.grid(row=1, column=0, sticky="ew", ipady=6, pady=(0, 6))

make_btn(search_frame, "🔍  Search", ACCENT_LT,
         lambda: search_employee(search_entry, employee_table), w=24
).grid(row=2, column=0, sticky="ew", ipady=4, pady=(0, 4))

make_btn(search_frame, "↺  Show All", TEXT_MID,
         lambda: show_employees(employee_table), w=24
).grid(row=3, column=0, sticky="ew", ipady=4, pady=(0, 16))

# ── TABLE PANEL ───────────────────────────────
table_card = Frame(columns, bg=BG_CARD,
                   highlightbackground=BORDER, highlightthickness=1)
table_card.grid(row=0, column=1, sticky="NSEW")

tbl_hdr = Frame(table_card, bg=ACCENT, pady=12)
tbl_hdr.pack(fill=X)
Label(tbl_hdr, text="📋  Employee Records",
      bg=ACCENT, fg=TEXT_WHITE,
      font=("Segoe UI", 11, "bold")).pack(side=LEFT, padx=16)

qbtn_frame = Frame(tbl_hdr, bg=ACCENT)
qbtn_frame.pack(side=RIGHT, padx=12)
for txt, color, cmd in [
    ("✅ Attendance", BTN_ATT, lambda: mark_attendance(employee_table)),
    ("📊 Analytics",  BTN_ANA, analytics_dashboard),
    ("📄 All Report", BTN_REP, generate_all_employee_report),
]:
    b = Button(qbtn_frame, text=txt, bg=color, fg=TEXT_WHITE,
               activebackground=color, activeforeground=TEXT_WHITE,
               font=("Segoe UI", 8, "bold"), relief="flat",
               cursor="hand2", padx=10, pady=4, command=cmd)
    b.pack(side=LEFT, padx=4)

tree_wrap = Frame(table_card, bg=BG_TABLE)
tree_wrap.pack(fill=BOTH, expand=True, padx=1, pady=1)

employee_table = ttk.Treeview(
    tree_wrap,
    columns=("ID", "Name", "Email", "Department", "Salary"),
    show="headings", selectmode="browse"
)
col_cfg = {
    "ID":         (55,  CENTER),
    "Name":       (180, W),
    "Email":      (220, W),
    "Department": (130, CENTER),
    "Salary":     (110, CENTER),
}
for col, (w, anchor) in col_cfg.items():
    employee_table.heading(col, text=col)
    employee_table.column(col, width=w, anchor=anchor, minwidth=w)

employee_table.tag_configure("odd",  background=BG_TABLE)
employee_table.tag_configure("even", background=ROW_ALT)

vsb = ttk.Scrollbar(tree_wrap, orient=VERTICAL, command=employee_table.yview)
employee_table.configure(yscrollcommand=vsb.set)
employee_table.pack(side=LEFT, fill=BOTH, expand=True)
vsb.pack(side=RIGHT, fill=Y)
employee_table.bind("<<TreeviewSelect>>", select_employee)

# ─────────────────────────────────────────────
#  STATUS BAR
# ─────────────────────────────────────────────
statusbar = Frame(root, bg=ACCENT, height=26)
statusbar.pack(side=BOTTOM, fill=X)
statusbar.pack_propagate(False)
status_var = StringVar(
    value="  Ready  |  Smart Employee Management & Analytics System")
Label(statusbar, textvariable=status_var,
      bg=ACCENT, fg="#BFDBFE",
      font=("Segoe UI", 8), anchor="w").pack(side=LEFT, padx=8)
Label(statusbar, text="Saniya Parihar  ⚡",
      bg=ACCENT, fg="#BFDBFE",
      font=("Segoe UI", 8)).pack(side=RIGHT, padx=12)

# ─────────────────────────────────────────────
#  BOOT
# ─────────────────────────────────────────────
create_login(root, employee_table)
root.mainloop()