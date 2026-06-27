from tkinter import messagebox, Toplevel, Frame, Label, Button
from database import connect_db
from datetime import datetime

# ─────────────────────────────────────────────
#  COLOR PALETTE  (matches main.py exactly)
# ─────────────────────────────────────────────
BG_MAIN    = "#F1F5F9"
BG_CARD    = "#FFFFFF"
ACCENT     = "#18326C"
BORDER     = "#E2E8F0"
TEXT_DARK  = "#0F172A"
TEXT_MID   = "#475569"
TEXT_LIGHT = "#94A3B8"
TEXT_WHITE = "#FFFFFF"
BTN_DEL    = "#DC2626"
BTN_ADD    = "#16A34A"
BTN_REP    = "#0891B2"
BTN_UPD    = "#D97706"


def _darken(hex_color):
    r = max(0, int(hex_color[1:3], 16) - 25)
    g = max(0, int(hex_color[3:5], 16) - 25)
    b = max(0, int(hex_color[5:7], 16) - 25)
    return f"#{r:02x}{g:02x}{b:02x}"


def _make_btn(parent, text, color, cmd, padx=16, pady=5):
    b = Button(
        parent, text=text,
        bg=color, fg=TEXT_WHITE,
        activebackground=_darken(color),
        activeforeground=TEXT_WHITE,
        relief="flat", cursor="hand2",
        font=("Segoe UI", 9, "bold"),
        padx=padx, pady=pady,
        command=cmd
    )
    b.bind("<Enter>", lambda e: b.config(bg=_darken(color)))
    b.bind("<Leave>", lambda e: b.config(bg=color))
    return b


# ─────────────────────────────────────────────
#  ALL EMPLOYEES REPORT
# ─────────────────────────────────────────────
def generate_all_employee_report():
    try:
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT employee_id, name, department, salary
            FROM employees
        """)
        records = cursor.fetchall()
        conn.close()

        filename = "All_Employees_Report.txt"
        with open(filename, "w", encoding="utf-8") as f:
            f.write("=" * 60 + "\n")
            f.write("              ALL EMPLOYEES REPORT\n")
            f.write(f"   Generated On : {datetime.now().strftime('%d-%m-%Y  %H:%M:%S')}\n")
            f.write("=" * 60 + "\n\n")
            f.write(f"{'ID':<8}{'NAME':<20}{'DEPARTMENT':<20}{'SALARY'}\n")
            f.write("-" * 60 + "\n")
            for rec in records:
                f.write(f"{rec[0]:<8}{rec[1]:<20}{rec[2]:<20}{rec[3]}\n")
            f.write("\n" + "-" * 60 + "\n")
            f.write(f"Total Employees : {len(records)}\n")
            f.write("=" * 60)

        _show_success_popup(
            "All Employees Report",
            filename,
            f"{len(records)} employee records exported successfully."
        )

    except Exception as e:
        messagebox.showerror("Error", str(e))


# ─────────────────────────────────────────────
#  SINGLE EMPLOYEE REPORT
# ─────────────────────────────────────────────
def generate_employee_report(employee_table):
    try:
        selected = employee_table.focus()
        if not selected:
            messagebox.showerror("Error", "Please select an employee first")
            return

        values = employee_table.item(selected, "values")
        employee_id = values[0]

        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM employees WHERE employee_id=%s", (employee_id,))
        employee = cursor.fetchone()
        cursor.execute(
            "SELECT COUNT(*) FROM attendance WHERE employee_id=%s",
            (employee_id,)
        )
        attendance_count = cursor.fetchone()[0]
        conn.close()

        filename = employee[1] + "_Report.txt"
        with open(filename, "w", encoding="utf-8") as f:
            f.write("=" * 60 + "\n")
            f.write("           EMPLOYEE DETAILED REPORT\n")
            f.write("=" * 60 + "\n\n")
            f.write(f"Generated On : {datetime.now().strftime('%d-%m-%Y')}\n\n")
            f.write("-" * 60 + "\n")
            f.write("EMPLOYEE INFORMATION\n")
            f.write("-" * 60 + "\n\n")
            f.write(f"Employee ID : {employee[0]}\n")
            f.write(f"Name        : {employee[1]}\n")
            f.write(f"Email       : {employee[2]}\n")
            f.write(f"Department  : {employee[3]}\n")
            f.write(f"Salary      : ₹{employee[4]}\n\n")
            f.write("-" * 60 + "\n")
            f.write("ATTENDANCE SUMMARY\n")
            f.write("-" * 60 + "\n\n")
            f.write(f"Present Days : {attendance_count}\n\n")
            f.write("-" * 60 + "\n")
            f.write("PERFORMANCE SECTION\n")
            f.write("-" * 60 + "\n\n")
            f.write("Performance Score : N/A\n")
            f.write("Projects Assigned : N/A\n")
            f.write("Manager Remarks   : N/A\n\n")
            f.write("=" * 60 + "\n")
            f.write("END OF REPORT\n")
            f.write("=" * 60)

        _show_success_popup(
            "Employee Report",
            filename,
            f"Report generated for  {employee[1]}\nAttendance: {attendance_count} day(s) present"
        )

    except Exception as e:
        messagebox.showerror("Error", str(e))


# ─────────────────────────────────────────────
#  PAYSLIP GENERATOR
# ─────────────────────────────────────────────
def generate_payslip(employee_table):
    try:
        selected = employee_table.focus()
        if not selected:
            messagebox.showerror("Error", "Please select an employee first")
            return

        values = employee_table.item(selected, "values")
        employee_id = values[0]

        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM employees WHERE employee_id=%s", (employee_id,))
        employee = cursor.fetchone()
        conn.close()

        salary     = float(employee[4])
        basic      = salary * 0.70
        hra        = salary * 0.20
        allowance  = salary * 0.10

        filename = employee[1] + "_Payslip.txt"
        with open(filename, "w", encoding="utf-8") as f:
            f.write("=" * 60 + "\n")
            f.write("               EMPLOYEE PAYSLIP\n")
            f.write("=" * 60 + "\n\n")
            f.write(f"Generated On : {datetime.now().strftime('%d-%m-%Y')}\n\n")
            f.write(f"Employee ID : {employee[0]}\n")
            f.write(f"Name        : {employee[1]}\n")
            f.write(f"Department  : {employee[3]}\n")
            f.write(f"Salary      : ₹{employee[4]}\n\n")
            f.write("-" * 60 + "\n")
            f.write("SALARY BREAKDOWN\n")
            f.write("-" * 60 + "\n\n")
            f.write(f"Basic Pay     : ₹{basic:.2f}\n")
            f.write(f"HRA           : ₹{hra:.2f}\n")
            f.write(f"Allowance     : ₹{allowance:.2f}\n")
            f.write(f"\nNet Salary    : ₹{salary:.2f}\n\n")
            f.write("=" * 60 + "\n")
            f.write("THIS IS A SYSTEM GENERATED PAYSLIP\n")
            f.write("=" * 60)

        _show_success_popup(
            "Payslip Generated",
            filename,
            f"Payslip for  {employee[1]}\n"
            f"Net Salary : ₹{salary:,.2f}\n"
            f"Basic : ₹{basic:,.2f}  |  HRA : ₹{hra:,.2f}  |  Allowance : ₹{allowance:,.2f}"
        )

    except Exception as e:
        messagebox.showerror("Error", str(e))


# ─────────────────────────────────────────────
#  STYLED SUCCESS POPUP
# ─────────────────────────────────────────────
def _show_success_popup(title, filename, detail):
    """Themed success window shown after every report generation."""
    win = Toplevel()
    win.title(title)
    win.geometry("420x260")
    win.resizable(False, False)
    win.configure(bg=BG_MAIN)
    win.grab_set()

    win.update_idletasks()
    sw, sh = win.winfo_screenwidth(), win.winfo_screenheight()
    win.geometry(f"420x260+{(sw-420)//2}+{(sh-260)//2}")

    # top bar
    topbar = Frame(win, bg=ACCENT, height=50)
    topbar.pack(fill="x")
    topbar.pack_propagate(False)
    Frame(topbar, bg=BTN_ADD, width=5).pack(side="left", fill="y")
    Label(topbar, text=f"📄  {title}",
          bg=ACCENT, fg=TEXT_WHITE,
          font=("Segoe UI", 12, "bold")).pack(side="left", padx=14)

    Frame(win, bg=BORDER, height=1).pack(fill="x")

    # card
    card = Frame(win, bg=BG_CARD,
                 highlightbackground=BORDER, highlightthickness=1)
    card.pack(fill="both", expand=True, padx=20, pady=14)

    # success icon + message
    icon_row = Frame(card, bg=BG_CARD, pady=14)
    icon_row.pack(fill="x", padx=20)
    Label(icon_row, text="✅", bg=BG_CARD,
          font=("Segoe UI", 28)).pack(side="left")
    right = Frame(icon_row, bg=BG_CARD)
    right.pack(side="left", padx=12)
    Label(right, text="Report Generated Successfully!",
          bg=BG_CARD, fg=BTN_ADD,
          font=("Segoe UI", 11, "bold")).pack(anchor="w")
    Label(right, text=detail,
          bg=BG_CARD, fg=TEXT_MID,
          font=("Segoe UI", 9),
          justify="left").pack(anchor="w", pady=(4, 0))

    Frame(card, bg=BORDER, height=1).pack(fill="x", padx=12)

    # filename display
    fname_row = Frame(card, bg=BG_CARD, padx=20, pady=10)
    fname_row.pack(fill="x")
    Label(fname_row, text="📁 Saved as :", bg=BG_CARD,
          fg=TEXT_MID, font=("Segoe UI", 9, "bold")).pack(side="left")
    Label(fname_row, text=filename, bg=BG_CARD,
          fg=BTN_REP, font=("Segoe UI", 9, "bold")).pack(side="left", padx=6)

    # close button
    btn_row = Frame(card, bg=BG_CARD, padx=20, pady=8)
    btn_row.pack(fill="x")
    _make_btn(btn_row, "✖  Close", BTN_DEL, win.destroy,
              padx=20, pady=6).pack(side="right")


# ─────────────────────────────────────────────
#  REPORT DASHBOARD  (like analytics_dashboard)
# ─────────────────────────────────────────────
def open_report_dashboard(employee_table):
    """
    A card-based popup listing all report actions.
    Call this from main.py if you want a central reports hub.
    """
    REPORTS = [
        (
            "📋", "All Employees Report",
            "Exports all employee records to a .txt file",
            BTN_REP,
            generate_all_employee_report
        ),
        (
            "👤", "Selected Employee Report",
            "Detailed report for the selected employee",
            "#7C3AED",
            lambda: generate_employee_report(employee_table)
        ),
        (
            "💰", "Generate Payslip",
            "Salary breakdown payslip for selected employee",
            BTN_ADD,
            lambda: generate_payslip(employee_table)
        ),
    ]

    dashboard = Toplevel()
    dashboard.title("Reports Dashboard — SEMAS")
    dashboard.geometry("700x420")
    dashboard.minsize(600, 380)
    dashboard.configure(bg=BG_MAIN)
    dashboard.grab_set()

    dashboard.update_idletasks()
    sw, sh = dashboard.winfo_screenwidth(), dashboard.winfo_screenheight()
    dashboard.geometry(f"700x420+{(sw-700)//2}+{(sh-420)//2}")

    # ── top bar ──────────────────────────────
    topbar = Frame(dashboard, bg=ACCENT, height=56)
    topbar.pack(fill="x")
    topbar.pack_propagate(False)
    Frame(topbar, bg=BTN_REP, width=6).pack(side="left", fill="y")
    Label(topbar, text="📄  Reports Dashboard",
          bg=ACCENT, fg=TEXT_WHITE,
          font=("Segoe UI", 14, "bold")).pack(side="left", padx=16)

    Button(topbar, text="✖  Close",
           bg=BTN_DEL, fg=TEXT_WHITE,
           activebackground=_darken(BTN_DEL),
           activeforeground=TEXT_WHITE,
           relief="flat", cursor="hand2",
           font=("Segoe UI", 9, "bold"),
           padx=14, pady=6,
           command=dashboard.destroy).pack(side="right", padx=16, pady=10)

    Frame(dashboard, bg=BORDER, height=1).pack(fill="x")

    # ── page header ──────────────────────────
    hdr = Frame(dashboard, bg=BG_MAIN, pady=14)
    hdr.pack(fill="x", padx=28)
    Label(hdr, text="Choose a Report to Generate",
          bg=BG_MAIN, fg=TEXT_DARK,
          font=("Segoe UI", 13, "bold")).pack(side="left")
    Label(hdr, text="  Reports are saved as .txt files in the project folder",
          bg=BG_MAIN, fg=TEXT_LIGHT,
          font=("Segoe UI", 9)).pack(side="left", pady=4)

    # ── cards ────────────────────────────────
    grid_outer = Frame(dashboard, bg=BG_MAIN)
    grid_outer.pack(fill="both", expand=True, padx=24, pady=(0, 20))

    for i, (icon, title, desc, color, cmd) in enumerate(REPORTS):
        card = Frame(grid_outer, bg=BG_CARD,
                     highlightbackground=BORDER,
                     highlightthickness=1,
                     cursor="hand2")
        card.grid(row=i, column=0, sticky="nsew", pady=(0, 12))
        grid_outer.columnconfigure(0, weight=1)

        Frame(card, bg=color, width=6).pack(side="left", fill="y")

        inner = Frame(card, bg=BG_CARD, padx=18, pady=14)
        inner.pack(side="left", fill="both", expand=True)

        top_row = Frame(inner, bg=BG_CARD)
        top_row.pack(fill="x")
        icon_lbl = Label(top_row, text=icon, bg=BG_CARD,
                         fg=color, font=("Segoe UI", 22))
        icon_lbl.pack(side="left")
        title_lbl = Label(top_row, text=title, bg=BG_CARD,
                          fg=TEXT_DARK, font=("Segoe UI", 11, "bold"))
        title_lbl.pack(side="left", padx=10)

        desc_lbl = Label(inner, text=desc, bg=BG_CARD,
                         fg=TEXT_MID, font=("Segoe UI", 9),
                         anchor="w", justify="left")
        desc_lbl.pack(fill="x", pady=(4, 8))

        btn = _make_btn(inner, "▶  Generate Report", color, cmd, padx=16, pady=5)
        btn.pack(anchor="w")

        # hover highlight on whole card
        def on_enter(e, c=card, clr=color):
            c.config(highlightbackground=clr)
        def on_leave(e, c=card):
            c.config(highlightbackground=BORDER)

        for w in (card, inner, icon_lbl, title_lbl, desc_lbl):
            w.bind("<Enter>", on_enter)
            w.bind("<Leave>", on_leave)

    # ── status bar ───────────────────────────
    statusbar = Frame(dashboard, bg=ACCENT, height=26)
    statusbar.pack(side="bottom", fill="x")
    statusbar.pack_propagate(False)
    Label(statusbar,
          text="  SEMAS  |  Reports Module  |  MahakTech Educa ⚡",
          bg=ACCENT, fg="#BFDBFE",
          font=("Segoe UI", 8)).pack(side="left", padx=8)