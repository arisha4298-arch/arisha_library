import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import date, timedelta

# ================= SETTINGS =================

LOAN_DAYS = 14          # kitne din ke liye book issue hogi
FINE_PER_DAY = 2        # late hone par Rs. per day jurmana
MAX_BOOKS_PER_STUDENT = 3

# ================= DATABASE =================

conn = sqlite3.connect("smart_library.db")
conn.execute("PRAGMA foreign_keys = ON")
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS books (
    book_id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    author TEXT NOT NULL,
    quantity INTEGER NOT NULL CHECK(quantity >= 0)
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS students (
    student_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    course TEXT NOT NULL
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS issues (
    issue_id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id INTEGER NOT NULL,
    student_id TEXT NOT NULL,
    issue_date TEXT NOT NULL,
    due_date TEXT NOT NULL,
    returned INTEGER DEFAULT 0,
    return_date TEXT,
    FOREIGN KEY(book_id) REFERENCES books(book_id),
    FOREIGN KEY(student_id) REFERENCES students(student_id)
)
""")

# Purani database me return_date column nahi hoga, to use add kar do
cur.execute("PRAGMA table_info(issues)")
if "return_date" not in [col[1] for col in cur.fetchall()]:
    cur.execute("ALTER TABLE issues ADD COLUMN return_date TEXT")

conn.commit()

# ================= COLORS =================

BLUE = "#1D4ED8"
DARK_BLUE = "#172554"
BG = "#EFF6FF"
WHITE = "#FFFFFF"
GREEN = "#15803D"
RED = "#DC2626"
ORANGE = "#EA580C"
TEXT = "#1F2937"

# ================= MAIN WINDOW =================

root = tk.Tk()
root.title("Smart Library Management System")
root.geometry("1100x700")
root.minsize(850, 600)
root.configure(bg=BG)

sidebar = tk.Frame(root, bg=DARK_BLUE, width=220)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

main_area = tk.Frame(root, bg=BG)
main_area.pack(side="left", fill="both", expand=True)

page_container = tk.Frame(main_area, bg=BG)
page_container.pack(fill="both", expand=True)


# ================= COMMON FUNCTIONS =================

def execute_query(query, params=()):
    cur.execute(query, params)
    conn.commit()


def clear_page():
    for widget in page_container.winfo_children():
        widget.destroy()


def heading(title, subtitle=""):
    tk.Label(
        page_container,
        text=title,
        font=("Arial", 23, "bold"),
        bg=BG,
        fg=DARK_BLUE
    ).pack(anchor="w", padx=25, pady=(20, 5))

    if subtitle:
        tk.Label(
            page_container,
            text=subtitle,
            font=("Arial", 10),
            bg=BG,
            fg=TEXT
        ).pack(anchor="w", padx=25, pady=(0, 15))


def make_entry(parent, label):
    tk.Label(
        parent,
        text=label,
        font=("Arial", 11, "bold"),
        bg=WHITE,
        fg=TEXT
    ).pack(anchor="w", padx=20, pady=(10, 3))

    entry = tk.Entry(
        parent,
        font=("Arial", 12),
        relief="solid",
        bd=1
    )
    entry.pack(fill="x", padx=20, ipady=7)
    return entry


def button(parent, text, command, color=BLUE):
    return tk.Button(
        parent,
        text=text,
        command=command,
        bg=color,
        fg=WHITE,
        activebackground=color,
        activeforeground=WHITE,
        font=("Arial", 10, "bold"),
        relief="flat",
        cursor="hand2",
        padx=12,
        pady=9
    )


def card(parent, title, value, color):
    box = tk.Frame(parent, bg=WHITE, bd=1, relief="solid")
    box.pack(side="left", fill="both", expand=True, padx=8)

    tk.Label(
        box,
        text=title,
        bg=WHITE,
        fg=TEXT,
        font=("Arial", 10, "bold")
    ).pack(pady=(18, 5))

    tk.Label(
        box,
        text=str(value),
        bg=WHITE,
        fg=color,
        font=("Arial", 25, "bold")
    ).pack(pady=(0, 18))


def show_page(page_function):
    clear_page()
    page_function()


def calc_fine(due_date, end_date):
    """Due date ke baad jitne din late hue, utna fine."""
    late_days = (end_date - date.fromisoformat(due_date)).days
    return max(0, late_days) * FINE_PER_DAY


def get_stats():
    cur.execute("SELECT COUNT(*) FROM books")
    total_titles = cur.fetchone()[0]

    cur.execute("SELECT COALESCE(SUM(quantity), 0) FROM books")
    available = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM issues WHERE returned = 0")
    issued = cur.fetchone()[0]

    cur.execute(
        "SELECT COUNT(*) FROM issues WHERE returned = 0 AND due_date < ?",
        (date.today().isoformat(),)
    )
    overdue = cur.fetchone()[0]

    return total_titles, available, issued, overdue


def create_table(parent, columns, widths=None):
    frame = tk.Frame(parent, bg=WHITE)
    frame.pack(fill="both", expand=True, padx=25, pady=12)

    table = ttk.Treeview(
        frame,
        columns=columns,
        show="headings"
    )

    for i, column in enumerate(columns):
        table.heading(column, text=column)
        width = widths[i] if widths else 130
        table.column(column, width=width, anchor="center")

    scrollbar = ttk.Scrollbar(
        frame,
        orient="vertical",
        command=table.yview
    )
    table.configure(yscrollcommand=scrollbar.set)

    table.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    return table


style = ttk.Style()
style.theme_use("clam")
style.configure(
    "Treeview",
    background=WHITE,
    foreground=TEXT,
    rowheight=30,
    fieldbackground=WHITE,
    font=("Arial", 10)
)
style.configure(
    "Treeview.Heading",
    background=BLUE,
    foreground=WHITE,
    font=("Arial", 10, "bold")
)


# ================= HOME PAGE =================

def home_page():
    heading(
        "Welcome to Smart Library",
        "Manage books, students and library records."
    )

    stats = tk.Frame(page_container, bg=BG)
    stats.pack(fill="x", padx=17, pady=20)

    total, available, issued, overdue = get_stats()

    card(stats, "BOOK TITLES", total, BLUE)
    card(stats, "AVAILABLE COPIES", available, GREEN)
    card(stats, "CURRENTLY ISSUED", issued, ORANGE)
    card(stats, "OVERDUE", overdue, RED)

    tk.Label(
        page_container,
        text="QUICK ACTIONS",
        font=("Arial", 15, "bold"),
        bg=BG,
        fg=DARK_BLUE
    ).pack(anchor="w", padx=25, pady=(20, 10))

    actions = [
        ("Add New Book", add_book_page),
        ("Register Student", student_page),
        ("Issue a Book", issue_page),
        ("Return a Book", return_page),
        ("View Book Collection", books_page),
        ("View Issue Records", records_page)
    ]

    for i in range(0, len(actions), 2):
        row = tk.Frame(page_container, bg=BG)
        row.pack(fill="x", padx=25, pady=7)

        for title, function in actions[i:i + 2]:
            button(
                row,
                title,
                lambda f=function: show_page(f)
            ).pack(side="left", fill="x", expand=True, padx=7)


# ================= ADD BOOK PAGE =================

def add_book_page():
    heading("Add New Book", "Enter the details of a new library book.")

    form = tk.Frame(page_container, bg=WHITE, bd=1, relief="solid")
    form.pack(fill="x", padx=35, pady=10)

    book_id = make_entry(form, "Book ID")
    title = make_entry(form, "Book Title")
    author = make_entry(form, "Author Name")
    quantity = make_entry(form, "Quantity")

    def save_book():
        try:
            bid = int(book_id.get())
            qty = int(quantity.get())
        except ValueError:
            messagebox.showerror(
                "Invalid Input",
                "Book ID and quantity must be numbers."
            )
            return

        if not title.get().strip() or not author.get().strip():
            messagebox.showwarning(
                "Missing Details",
                "Enter book title and author."
            )
            return

        if qty < 0:
            messagebox.showwarning(
                "Invalid Quantity",
                "Quantity cannot be negative."
            )
            return

        try:
            execute_query(
                "INSERT INTO books VALUES (?, ?, ?, ?)",
                (bid, title.get().strip(), author.get().strip(), qty)
            )
        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Error",
                "Book ID already exists or the details are invalid."
            )
            return

        messagebox.showinfo("Success", "Book added successfully!")
        show_page(books_page)

    button(form, "Save Book", save_book, GREEN).pack(
        fill="x", padx=20, pady=20
    )


# ================= VIEW / SEARCH BOOKS =================

def books_page():
    heading("Book Collection", "Search and manage all library books.")

    search_row = tk.Frame(page_container, bg=BG)
    search_row.pack(fill="x", padx=25, pady=5)

    search = tk.Entry(search_row, font=("Arial", 12))
    search.pack(side="left", fill="x", expand=True, ipady=7)

    def delete_selected():
        selected = table.selection()

        if not selected:
            messagebox.showwarning(
                "Select Book",
                "Select a book from the table first."
            )
            return

        bid = str(table.item(selected[0], "values")[0])

        cur.execute("""
            SELECT COUNT(*) FROM issues
            WHERE book_id = ? AND returned = 0
        """, (bid,))

        if cur.fetchone()[0]:
            messagebox.showwarning(
                "Book Issued",
                "Return the book before deleting it."
            )
            return

        if messagebox.askyesno("Confirm", "Delete selected book?"):
            try:
                execute_query("DELETE FROM books WHERE book_id = ?", (bid,))
                load_books()
            except sqlite3.IntegrityError:
                messagebox.showerror(
                    "Cannot Delete",
                    "This book has issue history, so it cannot be deleted."
                )

    button(
        page_container,
        "Delete Selected Book",
        delete_selected,
        RED
    ).pack(anchor="w", padx=25, pady=(8, 0))

    table = create_table(
        page_container,
        ("Book ID", "Title", "Author", "Available"),
        (90, 230, 200, 100)
    )

    def load_books(keyword=""):
        for item in table.get_children():
            table.delete(item)

        cur.execute("""
            SELECT book_id, title, author, quantity
            FROM books
            WHERE title LIKE ? OR author LIKE ?
            ORDER BY title
        """, (f"%{keyword}%", f"%{keyword}%"))

        for row in cur.fetchall():
            table.insert("", tk.END, values=row)

    button(
        search_row,
        "Search",
        lambda: load_books(search.get().strip())
    ).pack(side="left", padx=6)

    button(
        search_row,
        "Show All",
        lambda: (search.delete(0, tk.END), load_books())
    ).pack(side="left")

    search.bind("<Return>", lambda e: load_books(search.get().strip()))

    load_books()


# ================= STUDENT REGISTRATION =================

def student_page():
    heading("Student Registration", "Register students before issuing books.")

    form = tk.Frame(page_container, bg=WHITE, bd=1, relief="solid")
    form.pack(fill="x", padx=35, pady=10)

    student_id = make_entry(form, "Student ID")
    name = make_entry(form, "Student Name")
    course = make_entry(form, "Course / Branch")

    def save_student():
        sid = student_id.get().strip()
        student_name = name.get().strip()
        student_course = course.get().strip()

        if not sid or not student_name or not student_course:
            messagebox.showwarning(
                "Missing Details",
                "Please fill all fields."
            )
            return

        try:
            execute_query(
                "INSERT INTO students VALUES (?, ?, ?)",
                (sid, student_name, student_course)
            )
            messagebox.showinfo(
                "Success",
                "Student registered successfully!"
            )
            show_page(student_page)

        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Error",
                "This Student ID already exists."
            )

    button(form, "Register Student", save_student, GREEN).pack(
        fill="x", padx=20, pady=20
    )

    def delete_student():
        selected = table.selection()

        if not selected:
            messagebox.showwarning(
                "Select Student",
                "Pehle table se student select karein."
            )
            return

        sid = str(table.item(selected[0], "values")[0])

        cur.execute("""
            SELECT COUNT(*) FROM issues
            WHERE student_id = ? AND returned = 0
        """, (sid,))

        if cur.fetchone()[0]:
            messagebox.showwarning(
                "Book Issued",
                "Is student ke paas book issued hai. Pehle return karwayein."
            )
            return

        if messagebox.askyesno("Confirm", "Delete selected student?"):
            try:
                execute_query(
                    "DELETE FROM students WHERE student_id = ?",
                    (sid,)
                )
                load_students()
            except sqlite3.IntegrityError:
                messagebox.showerror(
                    "Cannot Delete",
                    "This student has issue history, so cannot be deleted."
                )

    button(
        page_container,
        "Delete Selected Student",
        delete_student,
        RED
    ).pack(anchor="w", padx=35, pady=(0, 5))

    table = create_table(
        page_container,
        ("Student ID", "Name", "Course"),
        (150, 220, 200)
    )

    def load_students():
        for item in table.get_children():
            table.delete(item)

        cur.execute("SELECT student_id, name, course FROM students")
        for row in cur.fetchall():
            table.insert("", tk.END, values=row)

    load_students()


# ================= ISSUE BOOK PAGE =================

def issue_page():
    heading("Issue Book", "Issue an available book to a registered student.")

    form = tk.Frame(page_container, bg=WHITE, bd=1, relief="solid")
    form.pack(fill="x", padx=35, pady=10)

    book_id = make_entry(form, "Book ID")
    student_id = make_entry(form, "Student ID")

    tk.Label(
        form,
        text=f"Loan period: {LOAN_DAYS} days   |   "
             f"Late fine: Rs. {FINE_PER_DAY}/day   |   "
             f"Max {MAX_BOOKS_PER_STUDENT} books per student",
        bg=WHITE,
        fg=BLUE,
        font=("Arial", 10, "bold")
    ).pack(anchor="w", padx=20, pady=10)

    def issue():
        try:
            bid = int(book_id.get())
        except ValueError:
            messagebox.showerror("Error", "Enter a valid Book ID.")
            return

        sid = student_id.get().strip()

        if not sid:
            messagebox.showerror("Error", "Enter Student ID.")
            return

        cur.execute(
            "SELECT title, quantity FROM books WHERE book_id = ?",
            (bid,)
        )
        book = cur.fetchone()

        cur.execute(
            "SELECT name FROM students WHERE student_id = ?",
            (sid,)
        )
        student = cur.fetchone()

        if not book:
            messagebox.showerror("Error", "Book not found.")
            return

        if not student:
            messagebox.showerror(
                "Error",
                "Student not found. Register the student first."
            )
            return

        if book[1] <= 0:
            messagebox.showwarning(
                "Unavailable",
                "No copies of this book are available."
            )
            return

        # Same student ko same book dobara issue na ho
        cur.execute("""
            SELECT COUNT(*) FROM issues
            WHERE book_id = ? AND student_id = ? AND returned = 0
        """, (bid, sid))

        if cur.fetchone()[0]:
            messagebox.showwarning(
                "Already Issued",
                "This student already has this book."
            )
            return

        # Ek student ki maximum limit
        cur.execute("""
            SELECT COUNT(*) FROM issues
            WHERE student_id = ? AND returned = 0
        """, (sid,))

        if cur.fetchone()[0] >= MAX_BOOKS_PER_STUDENT:
            messagebox.showwarning(
                "Limit Reached",
                f"A student can hold only {MAX_BOOKS_PER_STUDENT} books."
            )
            return

        today = date.today()
        due = today + timedelta(days=LOAN_DAYS)

        # Dono kaam ek saath hone chahiye (transaction)
        try:
            with conn:
                conn.execute("""
                    INSERT INTO issues
                    (book_id, student_id, issue_date, due_date, returned)
                    VALUES (?, ?, ?, ?, 0)
                """, (bid, sid, today.isoformat(), due.isoformat()))

                conn.execute(
                    "UPDATE books SET quantity = quantity - 1 "
                    "WHERE book_id = ?",
                    (bid,)
                )
        except sqlite3.Error as error:
            messagebox.showerror("Database Error", str(error))
            return

        messagebox.showinfo(
            "Book Issued",
            f"Book: {book[0]}\n"
            f"Student: {student[0]}\n"
            f"Issue Date: {today}\n"
            f"Due Date: {due}"
        )

        show_page(issue_page)

    button(form, "Issue Book", issue, GREEN).pack(
        fill="x", padx=20, pady=20
    )


# ================= RETURN BOOK PAGE =================

def return_page():
    heading(
        "Return Book",
        "Select an issued book from the table, or type its Issue ID."
    )

    form = tk.Frame(page_container, bg=WHITE, bd=1, relief="solid")
    form.pack(fill="x", padx=35, pady=10)

    issue_id = make_entry(form, "Issue ID")

    def return_book():
        try:
            iid = int(issue_id.get())
        except ValueError:
            messagebox.showerror("Error", "Enter a valid Issue ID.")
            return

        cur.execute("""
            SELECT book_id, student_id, due_date
            FROM issues
            WHERE issue_id = ? AND returned = 0
        """, (iid,))

        record = cur.fetchone()

        if not record:
            messagebox.showerror(
                "Error",
                "Active issue record not found."
            )
            return

        bid, sid, due_date = record
        today = date.today()
        fine = calc_fine(due_date, today)

        try:
            with conn:
                conn.execute(
                    "UPDATE issues SET returned = 1, return_date = ? "
                    "WHERE issue_id = ?",
                    (today.isoformat(), iid)
                )
                conn.execute(
                    "UPDATE books SET quantity = quantity + 1 "
                    "WHERE book_id = ?",
                    (bid,)
                )
        except sqlite3.Error as error:
            messagebox.showerror("Database Error", str(error))
            return

        message = f"Book returned successfully by student {sid}!"
        if fine:
            message += f"\n\nBook was late. Fine to collect: Rs. {fine}"

        messagebox.showinfo("Success", message)
        show_page(return_page)

    button(form, "Return Book", return_book, GREEN).pack(
        fill="x", padx=20, pady=20
    )

    table = create_table(
        page_container,
        ("Issue ID", "Book", "Student", "Due Date", "Fine (Rs.)"),
        (80, 200, 150, 110, 90)
    )
    table.tag_configure("overdue", foreground=RED)

    cur.execute("""
        SELECT i.issue_id, b.title, s.name, i.due_date
        FROM issues i
        JOIN books b ON i.book_id = b.book_id
        JOIN students s ON i.student_id = s.student_id
        WHERE i.returned = 0
        ORDER BY i.due_date
    """)

    today = date.today()

    for iid, title, student, due_date in cur.fetchall():
        fine = calc_fine(due_date, today)
        table.insert(
            "",
            tk.END,
            values=(iid, title, student, due_date, fine),
            tags=("overdue",) if fine else ()
        )

    def on_select(event):
        selected = table.selection()
        if selected:
            issue_id.delete(0, tk.END)
            issue_id.insert(0, table.item(selected[0], "values")[0])

    table.bind("<<TreeviewSelect>>", on_select)


# ================= ISSUE RECORDS PAGE =================

def records_page():
    heading("Issue Records", "View issued, returned and overdue books.")

    columns = (
        "Issue ID", "Book", "Student",
        "Issue Date", "Due Date", "Status", "Fine (Rs.)"
    )

    def delete_record():
        selected = table.selection()

        if not selected:
            messagebox.showwarning(
                "Select Record",
                "Pehle table se ek record select karein."
            )
            return

        values = table.item(selected[0], "values")
        iid = str(values[0])
        status = values[5]

        if status != "Returned":
            messagebox.showwarning(
                "Cannot Delete",
                "Sirf Returned records delete ho sakte hain.\n"
                "Pehle book return karwayein."
            )
            return

        if messagebox.askyesno(
            "Confirm",
            f"Issue ID {iid} ka record delete karna hai?"
        ):
            execute_query(
                "DELETE FROM issues WHERE issue_id = ? AND returned = 1",
                (iid,)
            )
            load_records()

    button(
        page_container,
        "Delete Selected Record",
        delete_record,
        RED
    ).pack(anchor="w", padx=25, pady=(0, 5))

    table = create_table(
        page_container,
        columns,
        (70, 150, 120, 100, 100, 90, 80)
    )
    table.tag_configure("overdue", foreground=RED)
    table.tag_configure("returned", foreground=GREEN)

    def load_records():
        for item in table.get_children():
            table.delete(item)

        cur.execute("""
            SELECT i.issue_id, b.title, s.name,
                   i.issue_date, i.due_date, i.returned, i.return_date
            FROM issues i
            JOIN books b ON i.book_id = b.book_id
            JOIN students s ON i.student_id = s.student_id
            ORDER BY i.issue_id DESC
        """)

        today = date.today()

        for row in cur.fetchall():
            (issue_id, title, student, issue_date,
             due_date, returned, return_date) = row

            if returned:
                status = "Returned"
                tag = "returned"
                end_date = (
                    date.fromisoformat(return_date) if return_date
                    else date.fromisoformat(due_date)
                )
                fine = calc_fine(due_date, end_date)
            elif date.fromisoformat(due_date) < today:
                status = "OVERDUE"
                tag = "overdue"
                fine = calc_fine(due_date, today)
            else:
                status = "Issued"
                tag = ""
                fine = 0

            table.insert(
                "",
                tk.END,
                values=(
                    issue_id, title, student,
                    issue_date, due_date, status, fine
                ),
                tags=(tag,) if tag else ()
            )

    load_records()


# ================= NAVIGATION =================

tk.Label(
    sidebar,
    text="📚 SMART LIBRARY",
    font=("Arial", 16, "bold"),
    bg=DARK_BLUE,
    fg=WHITE
).pack(pady=(25, 30))


def nav_button(text, function):
    button(
        sidebar,
        text,
        lambda: show_page(function),
        BLUE
    ).pack(fill="x", padx=12, pady=6)


nav_button("🏠  Home Dashboard", home_page)
nav_button("➕  Add New Book", add_book_page)
nav_button("📚  View Books", books_page)
nav_button("🎓  Students", student_page)
nav_button("📤  Issue Book", issue_page)
nav_button("📥  Return Book", return_page)
nav_button("📋  Issue Records", records_page)


# ================= CLOSE APP =================

def close_app():
    conn.close()
    root.destroy()


root.protocol("WM_DELETE_WINDOW", close_app)

# Open dashboard first
show_page(home_page)

root.mainloop()