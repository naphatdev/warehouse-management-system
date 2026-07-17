import sqlite3
import ttkbootstrap as tb
from ttkbootstrap.constants import *
from tkinter import messagebox


# ==========================
# DATABASE CONNECT
# ==========================
def connect_db():
    conn = sqlite3.connect("warehouse.db")
    return conn


# ==========================
# CREATE TABLES (ตาม ER Diagram)
# ==========================
def init_db():
    conn = connect_db()
    c = conn.cursor()

    # Supplier
    c.execute("""
    CREATE TABLE IF NOT EXISTS Supplier(
        SupplierID INTEGER PRIMARY KEY AUTOINCREMENT,
        SupplierName TEXT,
        Address TEXT,
        Phone TEXT,
        Email TEXT,
        ContactPerson TEXT
    )
    """)

    # Customer
    c.execute("""
    CREATE TABLE IF NOT EXISTS Customer(
        CustomerID INTEGER PRIMARY KEY AUTOINCREMENT,
        CustomerName TEXT,
        Address TEXT,
        Phone TEXT,
        Email TEXT
    )
    """)

    # Employee
    c.execute("""
    CREATE TABLE IF NOT EXISTS Employee(
        EmployeeID INTEGER PRIMARY KEY AUTOINCREMENT,
        FirstName TEXT,
        LastName TEXT,
        Position TEXT,
        Phone TEXT,
        Email TEXT
    )
    """)

    # Product
    c.execute("""
    CREATE TABLE IF NOT EXISTS Product(
        ProductID INTEGER PRIMARY KEY AUTOINCREMENT,
        ProductName TEXT,
        Category TEXT,
        Unit TEXT,
        Weight REAL,
        Price REAL
    )
    """)

    # Location
    c.execute("""
    CREATE TABLE IF NOT EXISTS Location(
        LocationID INTEGER PRIMARY KEY AUTOINCREMENT,
        LocationName TEXT,
        Capacity INTEGER
    )
    """)

    # Inbound
    c.execute("""
    CREATE TABLE IF NOT EXISTS Inbound(
        InboundID INTEGER PRIMARY KEY AUTOINCREMENT,
        InboundDate TEXT,
        InboundBy INTEGER,
        Status TEXT,
        SupplierID INTEGER,
        FOREIGN KEY(InboundBy) REFERENCES Employee(EmployeeID),
        FOREIGN KEY(SupplierID) REFERENCES Supplier(SupplierID)
    )
    """)

    # Inbound Detail
    c.execute("""
    CREATE TABLE IF NOT EXISTS InboundDetail(
        InboundDetailID INTEGER PRIMARY KEY AUTOINCREMENT,
        InboundID INTEGER,
        ProductID INTEGER,
        UnitPrice REAL,
        Quantity INTEGER,
        FOREIGN KEY(InboundID) REFERENCES Inbound(InboundID),
        FOREIGN KEY(ProductID) REFERENCES Product(ProductID)
    )
    """)

    # Outbound
    c.execute("""
    CREATE TABLE IF NOT EXISTS Outbound(
        OutboundID INTEGER PRIMARY KEY AUTOINCREMENT,
        OutboundDate TEXT,
        OutboundBy INTEGER,
        Status TEXT,
        CustomerID INTEGER,
        FOREIGN KEY(OutboundBy) REFERENCES Employee(EmployeeID),
        FOREIGN KEY(CustomerID) REFERENCES Customer(CustomerID)
    )
    """)

    # Outbound Detail
    c.execute("""
    CREATE TABLE IF NOT EXISTS OutboundDetail(
        OutboundDetailID INTEGER PRIMARY KEY AUTOINCREMENT,
        OutboundID INTEGER,
        ProductID INTEGER,
        UnitPrice REAL,
        Quantity INTEGER,
        FOREIGN KEY(OutboundID) REFERENCES Outbound(OutboundID),
        FOREIGN KEY(ProductID) REFERENCES Product(ProductID)
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS ActivityLog(
        LogID INTEGER PRIMARY KEY AUTOINCREMENT,
        TableName TEXT,
        Action TEXT,
        RecordID INTEGER,
        Description TEXT,
        Timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()


# ==========================
# GENERIC CRUD FUNCTIONS
# ==========================
def insert(table, fields, values):
    conn = connect_db()
    c = conn.cursor()
    sql = f"INSERT INTO {table} ({fields}) VALUES ({','.join(['?']*len(values))})"
    c.execute(sql, values)
    conn.commit()
    conn.close()


def update(table, set_fields, values, pk_field, pk_value):
    conn = connect_db()
    c = conn.cursor()
    sql = f"UPDATE {table} SET {set_fields} WHERE {pk_field}=?"
    c.execute(sql, values + [pk_value])
    conn.commit()
    conn.close()


def delete(table, pk_field, pk_value):
    conn = connect_db()
    c = conn.cursor()
    sql = f"DELETE FROM {table} WHERE {pk_field}=?"
    c.execute(sql, [pk_value])
    conn.commit()
    conn.close()


def get_all(table):
    conn = connect_db()
    c = conn.cursor()
    c.execute(f"SELECT * FROM {table}")
    rows = c.fetchall()
    conn.close()
    return rows

def log_action(table, action, record_id, desc=""):
    conn = connect_db()
    c = conn.cursor()
    c.execute("""
        INSERT INTO ActivityLog (TableName, Action, RecordID, Description)
        VALUES (?, ?, ?, ?)
    """, (table, action, record_id, desc))
    conn.commit()
    conn.close()



# ==========================
# GUI WINDOWS
# ==========================
def open_crud_window(title, table, fields):
    win = tb.Toplevel()
    win.title(title)
    win.geometry("1050x600")
    

    # FRAME หลัก แบ่งซ้าย-ขวา
    main_frame = tb.Frame(win)
    main_frame.pack(fill=BOTH, expand=True)

    # ==========================
    # FORM (LEFT)
    # ==========================
    form_frame = tb.Frame(main_frame, padding=15)
    form_frame.pack(side=LEFT, fill=Y)

    tb.Label(form_frame, text=title, font=("Arial", 16, "bold")).grid(row=0, column=0, columnspan=2, pady=10)

    entries = {}
    row_i = 1

    # ช่องกรอกข้อมูล + เส้นคั่นแนวนอน
    for label, field in fields:
        tb.Label(form_frame, text=label).grid(row=row_i, column=0, sticky=W, pady=3)
        entry = tb.Entry(form_frame, width=30)
        entry.grid(row=row_i, column=1, pady=3)
        entries[field] = entry

        # 🔹 เส้นคั่นแนวนอนใต้แต่ละช่อง
        sep = tb.Separator(form_frame, orient="horizontal")
        sep.grid(row=row_i + 1, column=0, columnspan=2, sticky="ew", pady=4)

        row_i += 2

    selected_pk = None

    # ==========================
    # VERTICAL SEPARATOR (เส้นคั่นแนวตั้ง)
    # ==========================
    vertical_sep = tb.Separator(main_frame, orient="vertical")
    vertical_sep.pack(side=LEFT, fill=Y, padx=10)

    # ==========================
    # TABLE (RIGHT)
    # ==========================
    table_frame = tb.Frame(main_frame, padding=10)
    table_frame.pack(side=RIGHT, fill=BOTH, expand=True)

    conn = connect_db()
    c = conn.cursor()
    c.execute(f"PRAGMA table_info({table})")
    col_info = c.fetchall()
    conn.close()

    col_names = [col[1] for col in col_info]
    pk_field = col_names[0]

    tree = tb.Treeview(table_frame, columns=col_names, show="headings", bootstyle=INFO)
    tree.pack(fill=BOTH, expand=True)


    for col in col_names:
        tree.heading(col, text=col)
        tree.column(col, width=150, anchor="center")



    


    

    # โหลดข้อมูล
    def refresh_table():
        for i in tree.get_children():
            tree.delete(i)

        conn = connect_db()
        c = conn.cursor()
        c.execute(f"SELECT * FROM {table}")
        rows = c.fetchall()
        conn.close()

        for r in rows:
            tree.insert("", END, values=r)

    refresh_table()

    # SELECT → Fill form
    def on_row_select(event):
        nonlocal selected_pk
        item = tree.focus()
        if not item:
            return
        values = tree.item(item, "values")
        selected_pk = values[0]

        for i, (_, field) in enumerate(fields, start=1):
            entries[field].delete(0, END)
            entries[field].insert(0, values[i])

    tree.bind("<<TreeviewSelect>>", on_row_select)

    # ADD
    def add_record():
        values = [entries[f].get() for _, f in fields]
        insert(table, ",".join(f for _, f in fields), values)
        # เพิ่มข้อมูล
        insert(table, ",".join(f for _, f in fields), values)

        # บันทึก Log
        log_action(table, "ADD", "NEW", f"Add new record: {values}")

        refresh_table()
        messagebox.showinfo("Success", "เพิ่มข้อมูลสำเร็จ")

    # UPDATE
    def update_record():
        nonlocal selected_pk
        if selected_pk is None:
            messagebox.showerror("Error", "กรุณาเลือกข้อมูลก่อน")
            return

        set_sql = ",".join([f"{f}=?" for _, f in fields])
        values = [entries[f].get() for _, f in fields]

        update(table, set_sql, values, pk_field, selected_pk)
        log_action(table, "UPDATE", selected_pk, f"Updated values: {values}")
        refresh_table()
        messagebox.showinfo("Success", "อัปเดตข้อมูลสำเร็จ")

    # DELETE
    def delete_record():
        nonlocal selected_pk
        if selected_pk is None:
            messagebox.showerror("Error", "เลือกข้อมูลก่อนลบ")
            return

        if messagebox.askyesno("Confirm", "ต้องการลบข้อมูลหรือไม่?"):
            delete(table, pk_field, selected_pk)
            refresh_table()
            messagebox.showinfo("Success", "ลบข้อมูลสำเร็จ")
            log_action(table, "DELETE", selected_pk, "Record deleted")


    # ปุ่ม
    tb.Button(form_frame, text="เพิ่มข้อมูล", width=20, bootstyle=SUCCESS, command=add_record)\
        .grid(row=row_i, column=0, pady=10)

    tb.Button(form_frame, text="อัปเดตข้อมูล", width=20, bootstyle=WARNING, command=update_record)\
        .grid(row=row_i, column=1, pady=10)

    tb.Button(form_frame, text="ลบข้อมูล", width=20, bootstyle=DANGER, command=delete_record)\
        .grid(row=row_i + 1, column=0, pady=10)




# ==========================
# MAIN MENU
# ==========================
def main_menu():
    root = tb.Window(themename="superhero")  # UI สวยพรีเมียม
    root.title("Warehouse Management System")
    root.geometry("700x500")

    tb.Label(root, text="WAREHOUSE MANAGEMENT SYSTEM", font=("Arial", 22, "bold")).pack(pady=20)

    btn_frame = tb.Frame(root)
    btn_frame.pack(pady=20)

    menu_list = [
        ("Supplier", "Supplier", [("SupplierName", "SupplierName"), ("Address","Address"), ("Phone","Phone"), ("Email","Email"), ("ContactPerson","ContactPerson")]),
        ("Customer", "Customer", [("CustomerName","CustomerName"),("Address","Address"),("Phone","Phone"),("Email","Email")]),
        ("Employee", "Employee", [("FirstName","FirstName"),("LastName","LastName"),("Position","Position"),("Phone","Phone"),("Email","Email")]),
        ("Product", "Product", [("ProductName","ProductName"),("Category","Category"),("Unit","Unit"),("Weight","Weight"),("Price","Price")]),
        ("Location", "Location", [("LocationName","LocationName"),("Capacity","Capacity")]),
        ("Activity Log", "ActivityLog", [
            ("Table", "TableName"), 
            ("Action", "Action"),
            ("RecordID", "RecordID"),
            ("Description", "Description"),
            ("Timestamp", "Timestamp")
        ]),
    ]

    for label, table, fields in menu_list:
        tb.Button(btn_frame, text=label, width=20, bootstyle=PRIMARY,
                  command=lambda t=table, f=fields, l=label:
                      open_crud_window(f"จัดการ {l}", t, f)).pack(pady=7)

    root.mainloop()


# ==========================
# RUN PROGRAM
# ==========================
if __name__ == "__main__":
    init_db()
    main_menu()
