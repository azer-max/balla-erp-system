import sqlite3
from datetime import datetime
from .utils import hash_password
from .models import User, Customer, Payment

def init_db():
    conn = sqlite3.connect('inventory.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
                 username TEXT PRIMARY KEY,
                 password TEXT,
                 role TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS inventory (
                 id INTEGER PRIMARY KEY AUTOINCREMENT,
                 item_type TEXT,
                 code TEXT,
                 category TEXT,
                 quantity INTEGER,
                 price REAL,
                 serials TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS sales (
                 invoice_id INTEGER PRIMARY KEY AUTOINCREMENT,
                 customer_name TEXT,
                 serials TEXT,
                 total_amount REAL,
                 discount REAL,
                 user TEXT,
                 date TEXT,
                 customer_id INTEGER,
                 paid_amount REAL)''')  # إضافة paid_amount
    c.execute('''CREATE TABLE IF NOT EXISTS expenses (
                 id INTEGER PRIMARY KEY AUTOINCREMENT,
                 amount REAL,
                 reason TEXT,
                 user TEXT,
                 date TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS customers (
                 id INTEGER PRIMARY KEY AUTOINCREMENT,
                 name TEXT,
                 phone TEXT,
                 address TEXT,
                 balance REAL)''')
    c.execute('''CREATE TABLE IF NOT EXISTS payments (
                 id INTEGER PRIMARY KEY AUTOINCREMENT,
                 customer_id INTEGER,
                 amount REAL,
                 date TEXT)''')  # جدول الدفعات
    c.execute("SELECT * FROM users WHERE username = 'admin'")
    if not c.fetchone():
        c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                  ('admin', hash_password('admin123'), 'Admin'))
    conn.commit()
    conn.close()

def add_item(item_type, code, category, quantity, price, serials):
    conn = sqlite3.connect('inventory.db')
    c = conn.cursor()
    c.execute("INSERT INTO inventory (item_type, code, category, quantity, price, serials) VALUES (?, ?, ?, ?, ?, ?)",
              (item_type, code, category, quantity, price, ','.join(serials)))
    item_id = c.lastrowid
    conn.commit()
    conn.close()
    return item_id

def add_invoice(customer_name, serials, total_amount, discount, user, customer_id=None, paid_amount=0.0):
    conn = sqlite3.connect('inventory.db')
    c = conn.cursor()
    c.execute("INSERT INTO sales (customer_name, serials, total_amount, discount, user, date, customer_id, paid_amount) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
              (customer_name, ','.join(serials), total_amount, discount, user, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), customer_id, paid_amount))
    invoice_id = c.lastrowid
    if customer_id and paid_amount < (total_amount - discount):
        remaining = total_amount - discount - paid_amount
        c.execute("UPDATE customers SET balance = balance + ? WHERE id = ?", (remaining, customer_id))
        conn.commit()
    conn.close()
    return invoice_id

def add_expense(amount, reason, user):
    conn = sqlite3.connect('inventory.db')
    c = conn.cursor()
    c.execute("INSERT INTO expenses (amount, reason, user, date) VALUES (?, ?, ?, ?)",
              (amount, reason, user, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()

def add_customer(name, phone, address):
    conn = sqlite3.connect('inventory.db')
    c = conn.cursor()
    c.execute("INSERT INTO customers (name, phone, address, balance) VALUES (?, ?, ?, ?)",
              (name, phone, address, 0.0))
    customer_id = c.lastrowid
    conn.commit()
    conn.close()
    return customer_id

def get_customer(customer_id):
    conn = sqlite3.connect('inventory.db')
    c = conn.cursor()
    c.execute("SELECT id, name, phone, address, balance FROM customers WHERE id = ?", (customer_id,))
    result = c.fetchone()
    conn.close()
    if result:
        return Customer(result[0], result[1], result[2], result[3], result[4])
    return None

def get_all_customers():
    conn = sqlite3.connect('inventory.db')
    c = conn.cursor()
    c.execute("SELECT id, name, phone, address, balance FROM customers")
    results = c.fetchall()
    conn.close()
    return [Customer(r[0], r[1], r[2], r[3], r[4]) for r in results]

def add_payment(customer_id, amount):
    conn = sqlite3.connect('inventory.db')
    c = conn.cursor()
    c.execute("INSERT INTO payments (customer_id, amount, date) VALUES (?, ?, ?)",
              (customer_id, amount, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    c.execute("UPDATE customers SET balance = balance - ? WHERE id = ?", (amount, customer_id))
    conn.commit()
    conn.close()

def get_payments(customer_id):
    conn = sqlite3.connect('inventory.db')
    c = conn.cursor()
    c.execute("SELECT id, customer_id, amount, date FROM payments WHERE customer_id = ?", (customer_id,))
    results = c.fetchall()
    conn.close()
    return [Payment(r[0], r[1], r[2], r[3]) for r in results]

def get_user(username):
    conn = sqlite3.connect('inventory.db')
    c = conn.cursor()
    c.execute("SELECT username, password, role FROM users WHERE username = ?", (username,))
    result = c.fetchone()
    conn.close()
    if result:
        return User(result[0], result[1], result[2])
    return None

def get_daily_report(date):
    conn = sqlite3.connect('inventory.db')
    c = conn.cursor()
    c.execute("SELECT * FROM sales WHERE date LIKE ?", (f"{date}%",))
    sales = c.fetchall()
    c.execute("SELECT * FROM expenses WHERE date LIKE ?", (f"{date}%",))
    expenses = c.fetchall()
    conn.close()
    return sales, expenses

def get_inventory():
    conn = sqlite3.connect('inventory.db')
    c = conn.cursor()
    c.execute("SELECT * FROM inventory")
    items = c.fetchall()
    conn.close()
    return items