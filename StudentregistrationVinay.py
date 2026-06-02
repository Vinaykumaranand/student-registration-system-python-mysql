import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector


# =====================================================
# DATABASE INITIALIZATION
# =====================================================

MYSQL_HOST = "localhost"
MYSQL_USER = "root"
MYSQL_PASSWORD = ""  # Change if your MySQL root has a password

DATABASE_NAME = "webgui"
TABLE_NAME = "registration"


def initialize_database():
    """
    Create database and table if they do not exist.
    """
    conn = None
    cursor = None

    try:
        conn = mysql.connector.connect(
            host=MYSQL_HOST,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD
        )

        cursor = conn.cursor()

        cursor.execute(
            f"CREATE DATABASE IF NOT EXISTS {DATABASE_NAME}"
        )

        cursor.execute(f"USE {DATABASE_NAME}")

        cursor.execute(
            f"""
            CREATE TABLE IF NOT EXISTS {TABLE_NAME}
            (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                course VARCHAR(100) NOT NULL,
                fee DECIMAL(10,2) NOT NULL
            )
            """
        )

        conn.commit()

    except mysql.connector.Error as err:
        messagebox.showerror(
            "Database Initialization Error",
            str(err)
        )

    finally:
        if cursor:
            cursor.close()

        if conn:
            conn.close()


# =====================================================
# DATABASE CONNECTION
# =====================================================

def get_db_connection():
    return mysql.connector.connect(
        host=MYSQL_HOST,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        database=DATABASE_NAME
    )


# =====================================================
# CLEAR INPUT FIELDS
# =====================================================

def clear_fields():

    e1.config(state="normal")

    e1.delete(0, tk.END)
    e2.delete(0, tk.END)
    e3.delete(0, tk.END)
    e4.delete(0, tk.END)

    e1.config(state="disabled")


# =====================================================
# ADD STUDENT
# =====================================================

def add_student():

    studentname = e2.get().strip()
    coursename = e3.get().strip()
    fee = e4.get().strip()

    if not studentname or not coursename or not fee:
        messagebox.showerror(
            "Input Error",
            "All fields are required."
        )
        return

    conn = None
    cursor = None

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        sql = """
        INSERT INTO registration(name, course, fee)
        VALUES(%s, %s, %s)
        """

        cursor.execute(
            sql,
            (studentname, coursename, fee)
        )

        conn.commit()

        messagebox.showinfo(
            "Success",
            "Student added successfully."
        )

        clear_fields()
        load_students()

    except mysql.connector.Error as err:
        messagebox.showerror(
            "Database Error",
            str(err)
        )

    finally:
        if cursor:
            cursor.close()

        if conn:
            conn.close()


# =====================================================
# UPDATE STUDENT
# =====================================================

def update_student():

    selected = listBox.selection()

    if not selected:
        messagebox.showerror(
            "Selection Error",
            "Please select a student record."
        )
        return

    studentid = e1.get()
    studentname = e2.get().strip()
    coursename = e3.get().strip()
    fee = e4.get().strip()

    if not studentname or not coursename or not fee:
        messagebox.showerror(
            "Input Error",
            "All fields are required."
        )
        return

    conn = None
    cursor = None

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        sql = """
        UPDATE registration
        SET name=%s,
            course=%s,
            fee=%s
        WHERE id=%s
        """

        cursor.execute(
            sql,
            (
                studentname,
                coursename,
                fee,
                studentid
            )
        )

        conn.commit()

        messagebox.showinfo(
            "Success",
            "Student updated successfully."
        )

        clear_fields()
        load_students()

    except mysql.connector.Error as err:
        messagebox.showerror(
            "Database Error",
            str(err)
        )

    finally:
        if cursor:
            cursor.close()

        if conn:
            conn.close()


# =====================================================
# DELETE STUDENT
# =====================================================

def delete_student():

    studentid = e1.get()

    if not studentid:
        messagebox.showerror(
            "Selection Error",
            "Please select a student record."
        )
        return

    answer = messagebox.askyesno(
        "Confirm Delete",
        "Do you want to delete this record?"
    )

    if not answer:
        return

    conn = None
    cursor = None

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        sql = "DELETE FROM registration WHERE id=%s"

        cursor.execute(
            sql,
            (studentid,)
        )

        conn.commit()

        messagebox.showinfo(
            "Success",
            "Student deleted successfully."
        )

        clear_fields()
        load_students()

    except mysql.connector.Error as err:
        messagebox.showerror(
            "Database Error",
            str(err)
        )

    finally:
        if cursor:
            cursor.close()

        if conn:
            conn.close()


# =====================================================
# LOAD STUDENTS
# =====================================================

def load_students():

    for item in listBox.get_children():
        listBox.delete(item)

    conn = None
    cursor = None

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT id, name, course, fee
            FROM registration
            ORDER BY id
            """
        )

        rows = cursor.fetchall()

        for row in rows:
            listBox.insert(
                "",
                tk.END,
                values=row
            )

    except mysql.connector.Error as err:
        messagebox.showerror(
            "Database Error",
            str(err)
        )

    finally:
        if cursor:
            cursor.close()

        if conn:
            conn.close()


# =====================================================
# TREEVIEW SELECT
# =====================================================

def on_treeview_select(event):

    selected = listBox.selection()

    if not selected:
        return

    item = listBox.item(selected[0])

    values = item["values"]

    if len(values) != 4:
        return

    studentid, studentname, coursename, fee = values

    e1.config(state="normal")

    e1.delete(0, tk.END)
    e1.insert(0, studentid)

    e2.delete(0, tk.END)
    e2.insert(0, studentname)

    e3.delete(0, tk.END)
    e3.insert(0, coursename)

    e4.delete(0, tk.END)
    e4.insert(0, fee)


# =====================================================
# MAIN WINDOW
# =====================================================

root = tk.Tk()

root.title("Student Registration System")
root.geometry("750x550")
root.resizable(False, False)

# =====================================================
# LABELS
# =====================================================

tk.Label(
    root,
    text="Student ID",
    font=("Arial", 11)
).grid(row=0, column=0, padx=10, pady=10)

tk.Label(
    root,
    text="Name",
    font=("Arial", 11)
).grid(row=1, column=0, padx=10, pady=10)

tk.Label(
    root,
    text="Course",
    font=("Arial", 11)
).grid(row=2, column=0, padx=10, pady=10)

tk.Label(
    root,
    text="Fee",
    font=("Arial", 11)
).grid(row=3, column=0, padx=10, pady=10)

# =====================================================
# ENTRY FIELDS
# =====================================================

e1 = tk.Entry(root, width=30)
e1.grid(row=0, column=1, padx=10, pady=10)
e1.config(state="disabled")

e2 = tk.Entry(root, width=30)
e2.grid(row=1, column=1, padx=10, pady=10)

e3 = tk.Entry(root, width=30)
e3.grid(row=2, column=1, padx=10, pady=10)

e4 = tk.Entry(root, width=30)
e4.grid(row=3, column=1, padx=10, pady=10)

# =====================================================
# BUTTONS
# =====================================================

tk.Button(
    root,
    text="Add Student",
    width=15,
    command=add_student
).grid(row=4, column=0, padx=10, pady=15)

tk.Button(
    root,
    text="Update Student",
    width=15,
    command=update_student
).grid(row=4, column=1, padx=10, pady=15)

tk.Button(
    root,
    text="Delete Student",
    width=15,
    command=delete_student
).grid(row=4, column=2, padx=10, pady=15)

# =====================================================
# TREEVIEW
# =====================================================

columns = (
    "id",
    "name",
    "course",
    "fee"
)

listBox = ttk.Treeview(
    root,
    columns=columns,
    show="headings",
    height=15
)

listBox.grid(
    row=5,
    column=0,
    columnspan=3,
    padx=10,
    pady=20
)

listBox.heading("id", text="ID")
listBox.heading("name", text="Name")
listBox.heading("course", text="Course")
listBox.heading("fee", text="Fee")

listBox.column("id", width=80)
listBox.column("name", width=200)
listBox.column("course", width=200)
listBox.column("fee", width=150)

listBox.bind(
    "<ButtonRelease-1>",
    on_treeview_select
)

# =====================================================
# APPLICATION STARTUP
# =====================================================

initialize_database()
load_students()

root.mainloop()