import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.animation import FuncAnimation
from tkinter import *
from tkinter import messagebox
from database import connect_db

COLORS = ["#2563EB","#7C3AED","#16A34A","#DB2777",
          "#D97706","#0891B2","#DC2626","#059669"]

REFRESH_MS = 5000   # refresh every 5 seconds

# ─────────────────────────────────────────────
#  SHARED: clean department data
# ─────────────────────────────────────────────
def _get_dept_df():
    conn = connect_db()
    df = pd.read_sql("""
        SELECT TRIM(UPPER(department)) AS department,
               COUNT(*) AS total
        FROM employees
        GROUP BY TRIM(UPPER(department))
        ORDER BY total DESC
    """, conn)
    conn.close()
    return df


def _darken(hex_color):
    r = max(0, int(hex_color[1:3], 16) - 25)
    g = max(0, int(hex_color[3:5], 16) - 25)
    b = max(0, int(hex_color[5:7], 16) - 25)
    return f"#{r:02x}{g:02x}{b:02x}"


# ─────────────────────────────────────────────
#  REAL-TIME CHART WINDOW
# ─────────────────────────────────────────────
def _open_realtime_window(title, draw_fn):
    """
    Opens a themed Tkinter window that:
      - embeds a matplotlib figure
      - calls draw_fn(ax, fig) every REFRESH_MS milliseconds
      - shows a live 🔴 LIVE indicator with last-updated time
    """
    ACCENT     = "#18326C"
    BG_MAIN    = "#F1F5F9"
    TEXT_WHITE = "#FFFFFF"
    BORDER     = "#E2E8F0"
    TEXT_LIGHT = "#94A3B8"

    win = Toplevel()
    win.title(f"{title} — SEMAS Live")
    win.geometry("860x600")
    win.minsize(700, 500)
    win.configure(bg=BG_MAIN)
    win.grab_set()

    # center
    win.update_idletasks()
    sw, sh = win.winfo_screenwidth(), win.winfo_screenheight()
    win.geometry(f"860x600+{(sw-860)//2}+{(sh-600)//2}")

    # ── top bar ──
    topbar = Frame(win, bg=ACCENT, height=52)
    topbar.pack(fill="x")
    topbar.pack_propagate(False)
    Frame(topbar, bg="#DB2777", width=5).pack(side="left", fill="y")
    Label(topbar, text=f"📊  {title}",
          bg=ACCENT, fg=TEXT_WHITE,
          font=("Segoe UI", 13, "bold")).pack(side="left", padx=14)

    # 🔴 LIVE badge
    live_frame = Frame(topbar, bg=ACCENT)
    live_frame.pack(side="left", padx=10)
    live_dot = Label(live_frame, text="●", bg=ACCENT,
                     fg="#22C55E", font=("Segoe UI", 10))
    live_dot.pack(side="left")
    Label(live_frame, text="LIVE", bg=ACCENT,
          fg="#22C55E", font=("Segoe UI", 8, "bold")).pack(side="left")

    # last updated label
    updated_var = StringVar(value="")
    Label(topbar, textvariable=updated_var,
          bg=ACCENT, fg="#93C5FD",
          font=("Segoe UI", 8)).pack(side="left", padx=6)

    # close button
    Button(topbar, text="✖  Close",
           bg="#DC2626", fg=TEXT_WHITE,
           activebackground="#b91c1c", activeforeground=TEXT_WHITE,
           relief="flat", cursor="hand2",
           font=("Segoe UI", 9, "bold"),
           padx=12, pady=4,
           command=win.destroy).pack(side="right", padx=14, pady=8)

    Frame(win, bg=BORDER, height=1).pack(fill="x")

    # ── figure ──
    fig, ax = plt.subplots(figsize=(8.5, 5))
    fig.patch.set_facecolor("#F1F5F9")

    canvas = FigureCanvasTkAgg(fig, master=win)
    canvas.get_tk_widget().pack(fill="both", expand=True, padx=14, pady=10)

    # ── status bar ──
    statusbar = Frame(win, bg=ACCENT, height=26)
    statusbar.pack(side="bottom", fill="x")
    statusbar.pack_propagate(False)
    Label(statusbar, text="  🔄 Auto-refreshes every 5 seconds  |  SEMAS Analytics  |  MahakTech Educa ⚡",
          bg=ACCENT, fg="#BFDBFE",
          font=("Segoe UI", 8)).pack(side="left", padx=8)

    # ── live dot blink ──
    blink_state = [True]
    def _blink():
        if not win.winfo_exists():
            return
        blink_state[0] = not blink_state[0]
        live_dot.config(fg="#22C55E" if blink_state[0] else ACCENT)
        win.after(800, _blink)
    _blink()

    # ── refresh loop ──
    def _refresh():
        if not win.winfo_exists():
            return
        try:
            ax.clear()
            draw_fn(ax, fig)
            canvas.draw_idle()
            from datetime import datetime
            updated_var.set(f"  Updated: {datetime.now().strftime('%H:%M:%S')}")
        except Exception as e:
            updated_var.set(f"  ⚠ Error: {str(e)[:40]}")
        win.after(REFRESH_MS, _refresh)

    # draw immediately, then schedule
    _refresh()


# =====================================
# 1. HORIZONTAL BAR — Employees per Dept
# =====================================
def _draw_department_chart(ax, fig):
    df = _get_dept_df()
    bar_colors = [COLORS[i % len(COLORS)] for i in range(len(df))]
    bars = ax.barh(df["department"], df["total"],
                   color=bar_colors, edgecolor="white",
                   linewidth=0.8, height=0.55)
    for bar in bars:
        w = bar.get_width()
        ax.text(w + 0.05, bar.get_y() + bar.get_height()/2,
                f"  {int(w)}", va="center",
                fontsize=10, fontweight="bold", color="#0F172A")
    ax.set_facecolor("#FFFFFF")
    ax.set_title("Employees per Department",
                 fontsize=14, fontweight="bold", pad=14, color="#0F172A")
    ax.set_xlabel("Number of Employees", fontsize=10, color="#475569")
    ax.set_ylabel("Department", fontsize=10, color="#475569")
    ax.tick_params(colors="#475569")
    ax.spines[["top","right"]].set_visible(False)
    ax.spines[["left","bottom"]].set_color("#E2E8F0")
    ax.set_xlim(0, df["total"].max() + 1.5)
    fig.tight_layout()

def show_department_chart():
    _open_realtime_window("Employees per Department", _draw_department_chart)


# =====================================
# 2. DONUT — Department Distribution
# =====================================
def _draw_department_pie(ax, fig):
    df = _get_dept_df()
    colors = [COLORS[i % len(COLORS)] for i in range(len(df))]
    ax.set_facecolor("#F1F5F9")
    wedges, texts, autotexts = ax.pie(
        df["total"], labels=None,
        autopct="%1.1f%%", colors=colors,
        startangle=140,
        wedgeprops={"edgecolor": "white", "linewidth": 2, "width": 0.55},
        pctdistance=0.75
    )
    for at in autotexts:
        at.set_fontsize(9)
        at.set_color("white")
        at.set_fontweight("bold")
    legend_patches = [
        mpatches.Patch(color=colors[i],
                       label=f"{df['department'].iloc[i]}  ({df['total'].iloc[i]})")
        for i in range(len(df))
    ]
    ax.legend(handles=legend_patches, loc="center left",
              bbox_to_anchor=(1, 0.5), fontsize=9,
              frameon=False, labelcolor="#0F172A")
    ax.set_title("Department Distribution",
                 fontsize=14, fontweight="bold", pad=14, color="#0F172A")
    fig.tight_layout()

def show_department_pie():
    _open_realtime_window("Department Distribution", _draw_department_pie)


# =====================================
# 3. HISTOGRAM — Salary Distribution
# =====================================
def _draw_salary_distribution(ax, fig):
    conn = connect_db()
    df = pd.read_sql("SELECT salary FROM employees", conn)
    conn.close()
    ax.set_facecolor("#FFFFFF")
    n, bins, patches = ax.hist(df["salary"], bins=6,
                               color="#16A34A", edgecolor="white", linewidth=0.8)
    max_n = max(n) if max(n) > 0 else 1
    for patch, val in zip(patches, n):
        patch.set_facecolor(plt.cm.Greens(0.3 + 0.7 * val / max_n))
    ax.set_title("Salary Distribution",
                 fontsize=14, fontweight="bold", pad=14, color="#0F172A")
    ax.set_xlabel("Salary (₹)", fontsize=10, color="#475569")
    ax.set_ylabel("Number of Employees", fontsize=10, color="#475569")
    ax.tick_params(colors="#475569")
    ax.spines[["top","right"]].set_visible(False)
    ax.spines[["left","bottom"]].set_color("#E2E8F0")
    fig.tight_layout()

def show_salary_distribution():
    _open_realtime_window("Salary Distribution", _draw_salary_distribution)


# =====================================
# 4. HORIZONTAL BAR — Top Paid Employees
# =====================================
def _draw_top_paid(ax, fig):
    conn = connect_db()
    df = pd.read_sql(
        "SELECT name, salary FROM employees ORDER BY salary DESC LIMIT 5", conn)
    conn.close()
    ax.set_facecolor("#FFFFFF")
    bar_colors = [COLORS[i % len(COLORS)] for i in range(len(df))]
    bars = ax.barh(df["name"], df["salary"],
                   color=bar_colors, edgecolor="white",
                   linewidth=0.8, height=0.5)
    for bar in bars:
        w = bar.get_width()
        ax.text(w + 200, bar.get_y() + bar.get_height()/2,
                f"  ₹{int(w):,}", va="center",
                fontsize=9, fontweight="bold", color="#0F172A")
    ax.set_title("Top 5 Paid Employees",
                 fontsize=14, fontweight="bold", pad=14, color="#0F172A")
    ax.set_xlabel("Salary (₹)", fontsize=10, color="#475569")
    ax.tick_params(colors="#475569")
    ax.spines[["top","right"]].set_visible(False)
    ax.spines[["left","bottom"]].set_color("#E2E8F0")
    ax.set_xlim(0, df["salary"].max() * 1.25)
    fig.tight_layout()

def show_top_paid_employees():
    _open_realtime_window("Top Paid Employees", _draw_top_paid)


# =====================================
# 5. SYSTEM STATISTICS (messagebox)
# =====================================
def show_statistics():
    try:
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM employees")
        total_employees = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(DISTINCT TRIM(UPPER(department))) FROM employees")
        total_departments = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM attendance")
        total_attendance = cursor.fetchone()[0]
        cursor.execute("SELECT AVG(salary) FROM employees")
        avg_salary = cursor.fetchone()[0] or 0
        cursor.execute("SELECT MAX(salary) FROM employees")
        highest_salary = cursor.fetchone()[0] or 0
        cursor.execute("SELECT MIN(salary) FROM employees")
        lowest_salary = cursor.fetchone()[0] or 0
        conn.close()
        messagebox.showinfo("System Statistics", f"""
Total Employees      : {total_employees}

Departments          : {total_departments}

Attendance Records   : {total_attendance}

Average Salary       : ₹{avg_salary:,.2f}

Highest Salary       : ₹{highest_salary:,.2f}

Lowest Salary        : ₹{lowest_salary:,.2f}
""")
    except Exception as e:
        messagebox.showerror("Error", str(e))


# =====================================
# ANALYTICS DASHBOARD
# =====================================
def analytics_dashboard():

    BG_MAIN    = "#F1F5F9"
    BG_CARD    = "#FFFFFF"
    ACCENT     = "#18326C"
    BORDER     = "#E2E8F0"
    TEXT_DARK  = "#0F172A"
    TEXT_MID   = "#475569"
    TEXT_WHITE = "#FFFFFF"
    TEXT_LIGHT = "#94A3B8"

    CHARTS = [
        ("📊", "Employees per Department", "Horizontal bar · auto-refreshes every 5s", "#2563EB", show_department_chart),
        ("🍩", "Department Distribution",  "Donut chart with legend · live updates",   "#7C3AED", show_department_pie),
        ("📈", "Salary Distribution",      "Gradient histogram · live updates",        "#16A34A", show_salary_distribution),
        ("🏆", "Top Paid Employees",       "Top 5 highest paid · live updates",        "#DB2777", show_top_paid_employees),
        ("📋", "System Statistics",        "Key metrics snapshot",                     "#D97706", show_statistics),
    ]

    dashboard = Toplevel()
    dashboard.title("Analytics Dashboard — SEMAS")
    dashboard.geometry("780x570")
    dashboard.minsize(700, 500)
    dashboard.configure(bg=BG_MAIN)
    dashboard.grab_set()

    dashboard.update_idletasks()
    sw, sh = dashboard.winfo_screenwidth(), dashboard.winfo_screenheight()
    dashboard.geometry(f"780x570+{(sw-780)//2}+{(sh-570)//2}")

    # top bar
    topbar = Frame(dashboard, bg=ACCENT, height=56)
    topbar.pack(fill="x")
    topbar.pack_propagate(False)
    Frame(topbar, bg="#DB2777", width=6).pack(side="left", fill="y")
    Label(topbar, text="📊  Analytics Dashboard",
          bg=ACCENT, fg=TEXT_WHITE,
          font=("Segoe UI", 14, "bold")).pack(side="left", padx=16)

    # live badge on dashboard too
    lf = Frame(topbar, bg=ACCENT)
    lf.pack(side="left", padx=6)
    Label(lf, text="● LIVE", bg=ACCENT, fg="#22C55E",
          font=("Segoe UI", 9, "bold")).pack()

    Button(topbar, text="✖  Close",
           bg="#DC2626", fg=TEXT_WHITE,
           activebackground="#b91c1c", activeforeground=TEXT_WHITE,
           relief="flat", cursor="hand2",
           font=("Segoe UI", 9, "bold"),
           padx=14, pady=6,
           command=dashboard.destroy).pack(side="right", padx=16, pady=10)

    Frame(dashboard, bg=BORDER, height=1).pack(fill="x")

    # page header
    hdr = Frame(dashboard, bg=BG_MAIN, pady=14)
    hdr.pack(fill="x", padx=28)
    Label(hdr, text="Choose a Report to Visualize",
          bg=BG_MAIN, fg=TEXT_DARK,
          font=("Segoe UI", 13, "bold")).pack(side="left")
    Label(hdr, text="  Charts auto-refresh every 5 seconds  🔄",
          bg=BG_MAIN, fg=TEXT_LIGHT,
          font=("Segoe UI", 9)).pack(side="left", pady=4)

    # cards grid
    grid_outer = Frame(dashboard, bg=BG_MAIN)
    grid_outer.pack(fill="both", expand=True, padx=24, pady=(0, 20))

    for i, (icon, title, desc, color, cmd) in enumerate(CHARTS):
        row = i // 2
        col = i % 2

        card = Frame(grid_outer, bg=BG_CARD,
                     highlightbackground=BORDER,
                     highlightthickness=1,
                     cursor="hand2")
        card.grid(row=row, column=col, sticky="nsew",
                  padx=(0, 12) if col == 0 else (0, 0),
                  pady=(0, 12))
        grid_outer.columnconfigure(col, weight=1)
        grid_outer.rowconfigure(row, weight=1)

        Frame(card, bg=color, width=5).pack(side="left", fill="y")

        inner = Frame(card, bg=BG_CARD, padx=16, pady=14)
        inner.pack(side="left", fill="both", expand=True)

        top_row = Frame(inner, bg=BG_CARD)
        top_row.pack(fill="x")
        icon_lbl = Label(top_row, text=icon, bg=BG_CARD,
                         fg=color, font=("Segoe UI", 22))
        icon_lbl.pack(side="left")
        title_lbl = Label(top_row, text=title, bg=BG_CARD,
                          fg=TEXT_DARK, font=("Segoe UI", 11, "bold"))
        title_lbl.pack(side="left", padx=10)

        # live badge on each card (except statistics)
        if cmd != show_statistics:
            Label(top_row, text="🔴 LIVE", bg=BG_CARD,
                  fg="#22C55E", font=("Segoe UI", 8, "bold")).pack(side="right")

        desc_lbl = Label(inner, text=desc, bg=BG_CARD,
                         fg=TEXT_MID, font=("Segoe UI", 9),
                         anchor="w", justify="left")
        desc_lbl.pack(fill="x", pady=(6, 10))

        btn = Button(inner, text="▶  Open Chart",
                     bg=color, fg=TEXT_WHITE,
                     activebackground=_darken(color),
                     activeforeground=TEXT_WHITE,
                     relief="flat", cursor="hand2",
                     font=("Segoe UI", 9, "bold"),
                     padx=16, pady=5,
                     command=cmd)
        btn.pack(anchor="w")

        def on_enter(e, c=card, clr=color):
            c.config(highlightbackground=clr)
        def on_leave(e, c=card):
            c.config(highlightbackground=BORDER)

        for w in (card, inner, icon_lbl, title_lbl, desc_lbl):
            w.bind("<Enter>", on_enter)
            w.bind("<Leave>", on_leave)
            w.bind("<Button-1>", lambda e, f=cmd: f())

    # status bar
    statusbar = Frame(dashboard, bg=ACCENT, height=28)
    statusbar.pack(side="bottom", fill="x")
    statusbar.pack_propagate(False)
    Label(statusbar,
          text="  🔄 All charts auto-refresh every 5s  |  SEMAS Analytics  |  MahakTech Educa ⚡",
          bg=ACCENT, fg="#BFDBFE",
          font=("Segoe UI", 8)).pack(side="left", padx=8)