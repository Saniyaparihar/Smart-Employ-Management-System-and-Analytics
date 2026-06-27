"""
attendance.py  —  Smart Employee Management & Analytics System

FIXES APPLIED:
  1. view_attendance() now uses LEFT JOIN so ALL employees appear,
     even those with no attendance record yet. New employees added
     after app startup are immediately visible.

  2. The query is a real-time fetch from MySQL every time the window
     opens and every time Refresh is clicked — no caching.

  3. The "Today" tab shows every employee with their current status:
       · Present  — attendance marked today
       · Absent   — no record for today
     The "All Logs" tab shows full historical records (old behaviour).

  4. mark_attendance() now also refreshes the open view window (if any)
     after confirming, so the status updates instantly without closing
     and reopening.
"""

from datetime import date
from tkinter import messagebox, StringVar, END
from tkinter import Toplevel, ttk, Frame, Label, Button, Entry
from database import connect_db

# ─────────────────────────────────────────────
#  COLOR PALETTE
# ─────────────────────────────────────────────
BG_MAIN    = "#F1F5F9"
BG_CARD    = "#FFFFFF"
BG_TABLE   = "#FFFFFF"
BG_INPUT   = "#F8FAFC"
ROW_ALT    = "#F8FAFC"

ACCENT     = "#18326C"
ACCENT_LT  = "#2563EB"
BTN_ATT    = "#7C3AED"
BTN_ADD    = "#16A34A"
BTN_DEL    = "#DC2626"
BTN_REP    = "#0891B2"

TEXT_DARK  = "#0F172A"
TEXT_MID   = "#475569"
TEXT_LIGHT = "#94A3B8"
TEXT_WHITE = "#FFFFFF"
BORDER     = "#E2E8F0"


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


# ─────────────────────────────────────────────────────────────────
#  MARK ATTENDANCE
#  Works from the main employee treeview (unchanged behaviour).
#  After confirming, it calls _refresh_cb if provided so the open
#  View Attendance window updates in real time.
# ─────────────────────────────────────────────────────────────────
def mark_attendance(employee_table, _refresh_cb=None):
    """
    Mark attendance for the employee selected in the main treeview.
    _refresh_cb: optional callable — called after successful mark
                 so any open attendance window can reload itself.
    """
    selected = employee_table.focus()
    if not selected:
        messagebox.showerror("Error", "Please select an employee first")
        return

    values = employee_table.item(selected, "values")
    employee_id = values[0]
    emp_name    = values[1]
    emp_dept    = values[3]

    _show_mark_popup(employee_id, emp_name, emp_dept, _refresh_cb)


def _show_mark_popup(employee_id, emp_name, emp_dept, _refresh_cb=None):
    """Shared confirmation popup used by both mark_attendance() and
    the inline Mark button inside view_attendance()."""

    win = Toplevel()
    win.title("Mark Attendance")
    win.resizable(False, False)
    win.configure(bg=BG_MAIN)
    win.grab_set()

    win.update_idletasks()
    sw, sh = win.winfo_screenwidth(), win.winfo_screenheight()
    win.geometry(f"420x320+{(sw-420)//2}+{(sh-320)//2}")

    # top bar
    topbar = Frame(win, bg=ACCENT, height=52)
    topbar.pack(fill="x")
    topbar.pack_propagate(False)
    Frame(topbar, bg=BTN_ATT, width=5).pack(side="left", fill="y")
    Label(topbar, text="✅  Mark Attendance",
          bg=ACCENT, fg=TEXT_WHITE,
          font=("Segoe UI", 13, "bold")).pack(side="left", padx=14)

    Frame(win, bg=BORDER, height=1).pack(fill="x")

    card = Frame(win, bg=BG_CARD,
                 highlightbackground=BORDER, highlightthickness=1)
    card.pack(fill="both", expand=True, padx=20, pady=16)

    # employee info block
    info = Frame(card, bg=BTN_ATT, pady=14)
    info.pack(fill="x")
    Label(info, text="👤", bg=BTN_ATT, fg=TEXT_WHITE,
          font=("Segoe UI", 22)).pack()
    Label(info, text=emp_name, bg=BTN_ATT, fg=TEXT_WHITE,
          font=("Segoe UI", 13, "bold")).pack()
    Label(info, text=f"Dept: {emp_dept}  |  ID: {employee_id}",
          bg=BTN_ATT, fg="#DDD6FE",
          font=("Segoe UI", 9)).pack(pady=(2, 0))

    # date info
    details = Frame(card, bg=BG_CARD, padx=24, pady=12)
    details.pack(fill="x")
    today = date.today().strftime("%d %B %Y")
    for lbl, val in [("Date", today), ("Status", "Present")]:
        row = Frame(details, bg=BG_CARD)
        row.pack(fill="x", pady=4)
        Label(row, text=lbl + "  :", bg=BG_CARD, fg=TEXT_MID,
              font=("Segoe UI", 9, "bold"), width=8, anchor="w").pack(side="left")
        Label(row, text=val, bg=BG_CARD, fg=TEXT_DARK,
              font=("Segoe UI", 10)).pack(side="left", padx=4)

    Frame(card, bg=BORDER, height=1).pack(fill="x", padx=16)

    btn_row = Frame(card, bg=BG_CARD, pady=14, padx=24)
    btn_row.pack(fill="x")

    def _confirm():
        try:
            conn = connect_db()
            cursor = conn.cursor()

            # Prevent duplicate for today
            cursor.execute(
                "SELECT id FROM attendance WHERE employee_id=%s AND attendance_date=%s",
                (employee_id, date.today())
            )
            if cursor.fetchone():
                conn.close()
                win.destroy()
                messagebox.showwarning(
                    "Already Marked",
                    f"Attendance for {emp_name} is already marked for today."
                )
                return

            cursor.execute(
                "INSERT INTO attendance (employee_id, attendance_date, status) "
                "VALUES (%s, %s, %s)",
                (employee_id, date.today(), "Present")
            )
            conn.commit()
            conn.close()
            win.destroy()

            # Refresh the attendance view window if it's open
            if _refresh_cb:
                _refresh_cb()

            messagebox.showinfo("Success", f"Attendance marked for {emp_name}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    _make_btn(btn_row, "✅  Confirm & Mark", BTN_ADD, _confirm,
              padx=20, pady=7).pack(side="left", padx=(0, 8))
    _make_btn(btn_row, "✖  Cancel", BTN_DEL, win.destroy,
              padx=20, pady=7).pack(side="left")

    statusbar = Frame(win, bg=ACCENT, height=24)
    statusbar.pack(side="bottom", fill="x")
    statusbar.pack_propagate(False)
    Label(statusbar, text="  SEMAS  |  Attendance Module  |  MahakTech Educa ⚡",
          bg=ACCENT, fg="#BFDBFE",
          font=("Segoe UI", 8)).pack(side="left", padx=8)


# ─────────────────────────────────────────────────────────────────
#  VIEW ATTENDANCE
#
#  Two tabs:
#    "Today" — LEFT JOIN so EVERY employee shows up, even if they
#              have no attendance record yet. New employees are
#              immediately visible. Status = Present or Absent.
#    "All Logs" — full history (original behaviour).
#
#  Both tabs fetch fresh data from MySQL every time they load and
#  every time the Refresh button is clicked.
# ─────────────────────────────────────────────────────────────────
def view_attendance():

    win = Toplevel()
    win.title("Attendance — SEMAS")
    win.geometry("920x600")
    win.minsize(760, 480)
    win.configure(bg=BG_MAIN)
    win.grab_set()

    win.update_idletasks()
    sw, sh = win.winfo_screenwidth(), win.winfo_screenheight()
    win.geometry(f"920x600+{(sw-920)//2}+{(sh-600)//2}")

    # ── treeview style ───────────────────────────────────────────
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Att.Treeview",
        background=BG_TABLE, foreground=TEXT_DARK,
        rowheight=34, fieldbackground=BG_TABLE,
        borderwidth=0, font=("Segoe UI", 10))
    style.configure("Att.Treeview.Heading",
        background=ACCENT, foreground=TEXT_WHITE,
        font=("Segoe UI", 10, "bold"), relief="flat", padding=6)
    style.map("Att.Treeview",
        background=[("selected", ACCENT_LT)],
        foreground=[("selected", TEXT_WHITE)])

    # ── top bar ─────────────────────────────────────────────────
    topbar = Frame(win, bg=ACCENT, height=56)
    topbar.pack(fill="x")
    topbar.pack_propagate(False)
    Frame(topbar, bg=BTN_ATT, width=6).pack(side="left", fill="y")
    Label(topbar, text="📋  Attendance Management",
          bg=ACCENT, fg=TEXT_WHITE,
          font=("Segoe UI", 14, "bold")).pack(side="left", padx=16)
    _make_btn(topbar, "✖  Close", BTN_DEL, win.destroy,
              padx=14, pady=6).pack(side="right", padx=16, pady=10)

    Frame(win, bg=BORDER, height=1).pack(fill="x")

    # ── summary strip ────────────────────────────────────────────
    summary_frame = Frame(win, bg=BG_MAIN)
    summary_frame.pack(fill="x", padx=24, pady=(12, 0))

    present_var = StringVar(value="—")
    absent_var  = StringVar(value="—")
    total_var   = StringVar(value="—")

    def _summary_card(parent, label, var, color):
        c = Frame(parent, bg=color, padx=20, pady=10)
        c.pack(side="left", padx=(0, 10))
        Label(c, textvariable=var, bg=color, fg=TEXT_WHITE,
              font=("Segoe UI", 18, "bold")).pack()
        Label(c, text=label, bg=color, fg="#E0E7FF",
              font=("Segoe UI", 8)).pack()

    _summary_card(summary_frame, "Present Today",  present_var, BTN_ADD)
    _summary_card(summary_frame, "Absent Today",   absent_var,  BTN_DEL)
    _summary_card(summary_frame, "Total Employees",total_var,   ACCENT)

    Label(summary_frame,
          text=f"📅  {date.today().strftime('%A, %d %B %Y')}",
          bg=BG_MAIN, fg=TEXT_MID,
          font=("Segoe UI", 10)).pack(side="right", padx=8)

    # ── filter bar ───────────────────────────────────────────────
    filter_bar = Frame(win, bg=BG_CARD,
                       highlightbackground=BORDER, highlightthickness=1)
    filter_bar.pack(fill="x", padx=24, pady=(10, 0))
    fi = Frame(filter_bar, bg=BG_CARD, padx=16, pady=10)
    fi.pack(fill="x")

    Label(fi, text="🔍  Filter by Name:",
          bg=BG_CARD, fg=TEXT_MID,
          font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0, 8))

    filter_entry = Entry(fi, font=("Segoe UI", 10),
                         relief="flat", bg=BG_INPUT, fg=TEXT_DARK,
                         insertbackground=ACCENT,
                         highlightthickness=1,
                         highlightbackground=BORDER,
                         highlightcolor=ACCENT, width=26)
    filter_entry.pack(side="left", ipady=5, padx=(0, 8))

    count_var = StringVar(value="")
    Label(fi, textvariable=count_var,
          bg=BG_CARD, fg=TEXT_LIGHT,
          font=("Segoe UI", 9)).pack(side="right", padx=8)

    # ── notebook tabs ─────────────────────────────────────────────
    nb_style = ttk.Style()
    nb_style.configure("TNotebook", background=BG_MAIN, borderwidth=0)
    nb_style.configure("TNotebook.Tab",
        font=("Segoe UI", 10, "bold"), padding=[14, 6])

    nb = ttk.Notebook(win)
    nb.pack(fill="both", expand=True, padx=24, pady=(10, 0))

    # ── TAB 1: TODAY ─────────────────────────────────────────────
    tab_today = Frame(nb, bg=BG_CARD)
    nb.add(tab_today, text="📅  Today's Status")

    today_hdr = Frame(tab_today, bg=ACCENT, pady=10)
    today_hdr.pack(fill="x")
    Label(today_hdr, text="  All Employees — Today's Attendance",
          bg=ACCENT, fg=TEXT_WHITE,
          font=("Segoe UI", 11, "bold")).pack(side="left", padx=12)

    today_tree_wrap = Frame(tab_today, bg=BG_TABLE)
    today_tree_wrap.pack(fill="both", expand=True, padx=1, pady=1)

    today_tree = ttk.Treeview(
        today_tree_wrap,
        columns=("ID", "Name", "Department", "Date", "Status"),
        show="headings", selectmode="browse",
        style="Att.Treeview"
    )
    today_col_cfg = {
        "ID":         (65,  "center"),
        "Name":       (200, "w"),
        "Department": (160, "center"),
        "Date":       (160, "center"),
        "Status":     (130, "center"),
    }
    for col, (w, anchor) in today_col_cfg.items():
        today_tree.heading(col, text=col)
        today_tree.column(col, width=w, anchor=anchor, minwidth=w)

    today_tree.tag_configure("present", foreground="#166534", background="#F0FDF4")
    today_tree.tag_configure("absent",  foreground="#991B1B", background="#FEF2F2")
    today_tree.tag_configure("odd",     background=BG_TABLE)
    today_tree.tag_configure("even",    background=ROW_ALT)

    vsb1 = ttk.Scrollbar(today_tree_wrap, orient="vertical",
                          command=today_tree.yview)
    today_tree.configure(yscrollcommand=vsb1.set)
    today_tree.pack(side="left", fill="both", expand=True)
    vsb1.pack(side="right", fill="y")

    # ── TAB 2: ALL LOGS ───────────────────────────────────────────
    tab_all = Frame(nb, bg=BG_CARD)
    nb.add(tab_all, text="📋  All Attendance Logs")

    all_hdr = Frame(tab_all, bg=ACCENT, pady=10)
    all_hdr.pack(fill="x")
    Label(all_hdr, text="  Complete Attendance History",
          bg=ACCENT, fg=TEXT_WHITE,
          font=("Segoe UI", 11, "bold")).pack(side="left", padx=12)

    all_tree_wrap = Frame(tab_all, bg=BG_TABLE)
    all_tree_wrap.pack(fill="both", expand=True, padx=1, pady=1)

    all_tree = ttk.Treeview(
        all_tree_wrap,
        columns=("ID", "Name", "Date", "Status"),
        show="headings", selectmode="browse",
        style="Att.Treeview"
    )
    all_col_cfg = {
        "ID":     (80,  "center"),
        "Name":   (240, "w"),
        "Date":   (200, "center"),
        "Status": (150, "center"),
    }
    for col, (w, anchor) in all_col_cfg.items():
        all_tree.heading(col, text=col)
        all_tree.column(col, width=w, anchor=anchor, minwidth=w)

    all_tree.tag_configure("odd",     background=BG_TABLE)
    all_tree.tag_configure("even",    background=ROW_ALT)
    all_tree.tag_configure("present", foreground="#16A34A")

    vsb2 = ttk.Scrollbar(all_tree_wrap, orient="vertical",
                          command=all_tree.yview)
    all_tree.configure(yscrollcommand=vsb2.set)
    all_tree.pack(side="left", fill="both", expand=True)
    vsb2.pack(side="right", fill="y")

    # ── MARK BUTTON in today tab ──────────────────────────────────
    mark_bar = Frame(tab_today, bg=BG_MAIN, pady=8)
    mark_bar.pack(fill="x", padx=8)

    def _mark_selected_from_list():
        """Mark attendance for whoever is selected in today's tab."""
        sel = today_tree.focus()
        if not sel:
            messagebox.showerror("No Selection",
                                 "Please select an employee from the list first.")
            return
        vals = today_tree.item(sel, "values")
        emp_id   = vals[0]
        emp_name = vals[1]
        emp_dept = vals[2]
        status   = vals[4]
        if status == "Present":
            messagebox.showinfo("Already Marked",
                                f"{emp_name} is already marked Present today.")
            return
        _show_mark_popup(emp_id, emp_name, emp_dept,
                         _refresh_cb=lambda: _load())

    _make_btn(mark_bar, "✅  Mark Selected as Present", BTN_ADD,
              _mark_selected_from_list, padx=16, pady=6).pack(side="left", padx=(0, 8))

    Label(mark_bar, text="← Select any Absent employee and click to mark Present",
          bg=BG_MAIN, fg=TEXT_LIGHT,
          font=("Segoe UI", 8, "italic")).pack(side="left")

    # ── CORE LOAD FUNCTION ────────────────────────────────────────
    # This is the key fix: uses LEFT JOIN so ALL employees appear,
    # including newly added ones with no attendance record yet.
    def _load(filter_text=None):
        if filter_text is None:
            filter_text = filter_entry.get()

        # ── Today tab ─────────────────────────────────────────────
        for row in today_tree.get_children():
            today_tree.delete(row)

        try:
            conn = connect_db()
            cursor = conn.cursor()

            # LEFT JOIN: every employee appears, NULL means no record today
            q = """
                SELECT
                    e.employee_id,
                    e.name,
                    e.department,
                    COALESCE(CAST(a.attendance_date AS CHAR), %s)  AS att_date,
                    COALESCE(a.status, 'Absent')                   AS status
                FROM employees e
                LEFT JOIN attendance a
                    ON  a.employee_id    = e.employee_id
                    AND a.attendance_date = %s
            """
            params = [str(date.today()), date.today()]

            if filter_text:
                q += " WHERE e.name LIKE %s"
                params.append("%" + filter_text + "%")

            q += " ORDER BY e.name ASC"
            cursor.execute(q, params)
            today_records = cursor.fetchall()

            present_count = sum(1 for r in today_records if r[4] == "Present")
            absent_count  = sum(1 for r in today_records if r[4] == "Absent")
            total_count   = len(today_records)

            present_var.set(str(present_count))
            absent_var.set(str(absent_count))
            total_var.set(str(total_count))
            count_var.set(f"{total_count} employee(s)")

            for i, record in enumerate(today_records):
                status = record[4]
                tag = "present" if status == "Present" else "absent"
                today_tree.insert("", END, values=record, tags=(tag,))

            # ── All Logs tab ───────────────────────────────────────
            for row in all_tree.get_children():
                all_tree.delete(row)

            if filter_text:
                cursor.execute("""
                    SELECT e.employee_id, e.name, a.attendance_date, a.status
                    FROM attendance a
                    JOIN employees e ON a.employee_id = e.employee_id
                    WHERE e.name LIKE %s
                    ORDER BY a.attendance_date DESC
                """, ("%" + filter_text + "%",))
            else:
                cursor.execute("""
                    SELECT e.employee_id, e.name, a.attendance_date, a.status
                    FROM attendance a
                    JOIN employees e ON a.employee_id = e.employee_id
                    ORDER BY a.attendance_date DESC
                """)
            all_records = cursor.fetchall()
            conn.close()

            for i, record in enumerate(all_records):
                tag = "present" if record[3] == "Present" else ("even" if i % 2 == 0 else "odd")
                all_tree.insert("", END, values=record, tags=(tag,))

        except Exception as e:
            messagebox.showerror("Database Error", str(e))

    # ── REFRESH BUTTON ────────────────────────────────────────────
    _make_btn(today_hdr, "↺  Refresh", BTN_REP,
              lambda: _load(), padx=12, pady=4).pack(side="right", padx=12)
    _make_btn(all_hdr, "↺  Refresh", BTN_REP,
              lambda: _load(), padx=12, pady=4).pack(side="right", padx=12)

    # Live filter
    filter_entry.bind("<KeyRelease>", lambda e: _load())

    # ── STATUS BAR ────────────────────────────────────────────────
    statusbar = Frame(win, bg=ACCENT, height=26)
    statusbar.pack(side="bottom", fill="x")
    statusbar.pack_propagate(False)
    Label(statusbar,
          text="  SEMAS  |  Attendance Module  |  MahakTech Educa ⚡",
          bg=ACCENT, fg="#BFDBFE",
          font=("Segoe UI", 8)).pack(side="left", padx=8)

    last_updated = StringVar(value="")
    Label(statusbar, textvariable=last_updated,
          bg=ACCENT, fg="#BFDBFE",
          font=("Segoe UI", 8)).pack(side="right", padx=12)

    # ── AUTO-REFRESH every 15 seconds (like analytics dashboard) ──
    def _auto_refresh():
        _load()
        last_updated.set(f"Last updated: {date.today().strftime('%H:%M:%S')}  ")
        win.after(15000, _auto_refresh)

    # Initial load
    _auto_refresh()