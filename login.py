from tkinter import *
from tkinter import messagebox
from employee import show_employees


def login(root, employee_table):
    username = username_entry.get()
    password = password_entry.get()

    if username == "admin" and password == "admin123":
        login_window.destroy()

        # Maximise first, THEN reveal.
        # If deiconify() came first the window would flash at normal
        # size before snapping to fullscreen.
        root.state("zoomed")
        root.deiconify()

        # Load the employee table now — after auth, not before.
        show_employees(employee_table)

    else:
        messagebox.showerror("Error", "Invalid Username or Password")


def create_login(root, employee_table):
    """
    employee_table is passed in from main.py so this module never
    needs to import main — that circular import was what caused a
    second login window to appear after successful authentication.
    """
    global login_window
    global username_entry
    global password_entry

    login_window = Toplevel(root)
    login_window.title("Smart Employee Management System")
    login_window.resizable(False, False)
    login_window.configure(bg="#111827")
    login_window.grab_set()
    login_window.focus_force()

    # Centre on screen
    login_window.update_idletasks()
    sw = login_window.winfo_screenwidth()
    sh = login_window.winfo_screenheight()
    login_window.geometry(f"1000x650+{(sw - 1000)//2}+{(sh - 650)//2}")

    # ── LEFT PANEL ────────────────────────────
    left_frame = Frame(login_window, bg="#18326C")
    left_frame.place(x=0, y=0, width=420, height=650)

    Label(left_frame, text="SMART EMPLOYEE",
          bg="#18326C", fg="white",
          font=("Segoe UI", 24, "bold")).pack(pady=(80, 10))

    Label(left_frame, text="MANAGEMENT &\nANALYTICS SYSTEM",
          bg="#18326C", fg="white",
          font=("Segoe UI", 20, "bold"),
          justify="center").pack()

    Label(left_frame,
          text="Manage employees smarter.\nTrack attendance.\nGenerate reports.\nAnalyze workforce data.",
          bg="#18326C", fg="#DBEAFE",
          font=("Segoe UI", 11), justify="center").pack(pady=40)

    for item in ["✓ Employee Management", "✓ Attendance Tracking",
                 "✓ Analytics Dashboard", "✓ Report Generation"]:
        Label(left_frame, text=item, bg="#18326C", fg="white",
              font=("Segoe UI", 11)).pack(anchor="w", padx=60, pady=8)

    # ── RIGHT PANEL ───────────────────────────
    right_frame = Frame(login_window, bg="#F8FAFC")
    right_frame.place(x=420, y=0, width=580, height=650)

    Label(right_frame, text="Welcome Back",
          bg="#F8FAFC", fg="#000309",
          font=("Segoe UI", 28, "bold")).pack(pady=(120, 5))

    Label(right_frame, text="Please login to continue",
          bg="#F8FAFC", fg="#64748B",
          font=("Segoe UI", 11)).pack()

    Label(right_frame, text="Username",
          bg="#F8FAFC", fg="#00040A",
          font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=120, pady=(40, 5))

    username_entry = Entry(right_frame, font=("Segoe UI", 12),
                           relief="flat", bg="#E5E7EB", width=30)
    username_entry.pack(ipady=8)

    Label(right_frame, text="Password",
          bg="#F8FAFC", fg="#00040A",
          font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=120, pady=(25, 5))

    password_entry = Entry(right_frame, show="*",
                           font=("Segoe UI", 12),
                           relief="flat", bg="#E5E7EB", width=30)
    password_entry.pack(ipady=8)

    Button(right_frame, text="LOGIN",
           bg="#18326C", fg="white",
           activebackground="#122558", activeforeground="white",
           relief="flat", cursor="hand2",
           font=("Segoe UI", 12, "bold"),
           command=lambda: login(root, employee_table)
           ).pack(pady=45, ipadx=80, ipady=10)

    Label(right_frame, text="Admin Access Only",
          bg="#F8FAFC", fg="#94A3B8",
          font=("Segoe UI", 9)).pack()

    # Enter key submits the form
    login_window.bind("<Return>", lambda e: login(root, employee_table))

    # Closing the login window exits the app
    login_window.protocol("WM_DELETE_WINDOW", root.destroy)

    username_entry.focus_set()