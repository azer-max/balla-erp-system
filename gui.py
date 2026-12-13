import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk
from .database import init_db, add_item, add_invoice, add_expense, get_user, get_daily_report, get_inventory, add_customer, get_all_customers, add_payment, get_payments
from .pdf_generator import generate_serial_pdf, generate_invoice_pdf
from .utils import generate_serials, verify_password
from .barcode_generator import generate_barcode
from PIL import Image, ImageTk
import pandas as pd
import os
import random

# Define color scheme for the application
COLORS = {
    'primary': '#1E88E5',  # Blue
    'secondary': '#26A69A',  # Teal
    'accent': '#FF8F00',  # Amber
    'background': '#F5F5F5',  # Light Gray
    'text': '#212121',  # Dark Gray
    'light_text': '#FFFFFF',  # White
    'success': '#43A047',  # Green
    'warning': '#FDD835',  # Yellow
    'error': '#E53935',  # Red
    'button_bg': '#1976D2',  # Darker Blue
    'button_hover': '#1565C0',  # Even Darker Blue
    'frame_bg': '#FFFFFF',  # White
}

class InventoryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("نظام إدارة الباله")
        # Make the application full screen
        self.root.attributes('-fullscreen', True)
        # Alternative method for Windows
        # self.root.state('zoomed')
        # Get screen dimensions and set window size
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        self.root.geometry(f"{screen_width}x{screen_height}+0+0")
        # Add escape key binding to exit fullscreen if needed
        self.root.bind("<Escape>", lambda event: self.toggle_fullscreen())
        
        self.current_user = None
        self.current_role = None
        init_db()
        self.load_icons()
        self.show_login()

    def load_icons(self):
        self.icons = {}
        icon_files = {
            'add': 'add.png',
            'invoice': 'invoice.png',
            'expense': 'expense.png',
            'report': 'report.png',
            'user': 'user.png',
            'logout': 'logout.png',
            'customer': 'customer.png'
        }
        for key, file in icon_files.items():
            path = os.path.join('icons', file)
            if os.path.exists(path):
                img = Image.open(path).resize((24, 24))
                self.icons[key] = ImageTk.PhotoImage(img)

    def show_login(self):
        for widget in self.root.winfo_children():
            widget.destroy()
            
        # Configure the root window background
        self.root.configure(bg=COLORS['background'])
        
        # Create a centered frame for login
        login_frame = tk.Frame(self.root, bg=COLORS['frame_bg'], padx=30, pady=30, 
                              relief=tk.RAISED, borderwidth=2)
        
        # Calculate center position
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        frame_width = 400
        frame_height = 300
        x = (screen_width - frame_width) // 2
        y = (screen_height - frame_height) // 2
        
        # Place the frame in the center
        login_frame.place(x=x, y=y, width=frame_width, height=frame_height)
        
        # Add company logo/title at the top
        title_label = tk.Label(login_frame, text="نظام إدارة الباله", 
                              font=("Arial", 24, "bold"), 
                              fg=COLORS['primary'], bg=COLORS['frame_bg'])
        title_label.pack(pady=(0, 20))
        
        # Create a sub-frame for the form elements
        form_frame = tk.Frame(login_frame, bg=COLORS['frame_bg'])
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        # Username field
        username_label = tk.Label(form_frame, text="اسم المستخدم", 
                                 font=("Arial", 12), 
                                 fg=COLORS['text'], bg=COLORS['frame_bg'])
        username_label.pack(anchor=tk.W, pady=(10, 5))
        
        username_entry = tk.Entry(form_frame, font=("Arial", 12), 
                                 width=30, bd=2, relief=tk.GROOVE)
        username_entry.pack(fill=tk.X, pady=(0, 10))
        
        # Password field
        password_label = tk.Label(form_frame, text="كلمة المرور", 
                                 font=("Arial", 12), 
                                 fg=COLORS['text'], bg=COLORS['frame_bg'])
        password_label.pack(anchor=tk.W, pady=(10, 5))
        
        password_entry = tk.Entry(form_frame, font=("Arial", 12), 
                                 width=30, bd=2, relief=tk.GROOVE, show="*")
        password_entry.pack(fill=tk.X, pady=(0, 20))
        
        # Login button
        login_button = tk.Button(form_frame, text="تسجيل الدخول", 
                                image=self.icons.get('user', ''), 
                                compound=tk.LEFT, 
                                font=("Arial", 12, "bold"),
                                bg=COLORS['button_bg'], 
                                fg=COLORS['light_text'],
                                activebackground=COLORS['button_hover'],
                                activeforeground=COLORS['light_text'],
                                padx=10, pady=5, bd=0,
                                command=lambda: self.login(username_entry.get(), password_entry.get()))
        login_button.pack(pady=10)
        
        # Add a decorative footer
        footer = tk.Label(login_frame, text="© 2025 Balla ERP System", 
                         font=("Arial", 8), 
                         fg=COLORS['secondary'], bg=COLORS['frame_bg'])
        footer.pack(side=tk.BOTTOM, pady=5)

    def login(self, username, password):
        user = get_user(username)
        if user and verify_password(password, user.password):
            self.current_user = user.username
            self.current_role = user.role
            self.show_main_menu()
        else:
            messagebox.showerror("خطأ", "بيانات تسجيل الدخول غير صحيحة")

    def show_main_menu(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        tk.Button(self.root, text="إضافة صنف", image=self.icons.get('add', ''), compound=tk.LEFT, font=("Arial", 12),
                  command=self.add_item).grid(row=0, column=0, padx=10, pady=10)
        tk.Button(self.root, text="إنشاء فاتورة", image=self.icons.get('invoice', ''), compound=tk.LEFT, font=("Arial", 12),
                  command=self.create_invoice).grid(row=1, column=0, padx=10, pady=10)
        tk.Button(self.root, text="إضافة مصروف", image=self.icons.get('expense', ''), compound=tk.LEFT, font=("Arial", 12),
                  command=self.add_expense).grid(row=2, column=0, padx=10, pady=10)
        tk.Button(self.root, text="عرض التقارير", image=self.icons.get('report', ''), compound=tk.LEFT, font=("Arial", 12),
                  command=self.view_reports).grid(row=3, column=0, padx=10, pady=10)
        tk.Button(self.root, text="إدارة العملاء", image=self.icons.get('customer', ''), compound=tk.LEFT, font=("Arial", 12),
                  command=self.show_customers).grid(row=4, column=0, padx=10, pady=10)
        if self.current_role == "Admin":
            tk.Button(self.root, text="إدارة المستخدمين", image=self.icons.get('user', ''), compound=tk.LEFT, font=("Arial", 12),
                      command=self.manage_users).grid(row=5, column=0, padx=10, pady=10)
        tk.Button(self.root, text="تسجيل الخروج", image=self.icons.get('logout', ''), compound=tk.LEFT, font=("Arial", 12),
                  command=self.show_login).grid(row=6, column=0, padx=10, pady=10)

    def add_item(self):
        window = tk.Toplevel(self.root)
        window.title("إضافة صنف")
        categories = []
        def add_category():
            cat_window = tk.Toplevel(window)
            cat_window.title("إضافة فئة")
            tk.Label(cat_window, text="اسم الفئة", font=("Arial", 12)).grid(row=0, column=0, padx=10, pady=5)
            cat_name = tk.Entry(cat_window)
            cat_name.grid(row=0, column=1)
            tk.Label(cat_window, text="الكمية", font=("Arial", 12)).grid(row=1, column=0, padx=10, pady=5)
            cat_quantity = tk.Entry(cat_window)
            cat_quantity.grid(row=1, column=1)
            tk.Label(cat_window, text="السعر", font=("Arial", 12)).grid(row=2, column=0, padx=10, pady=5)
            cat_price = tk.Entry(cat_window)
            cat_price.grid(row=2, column=1)
            tk.Button(cat_window, text="إضافة", font=("Arial", 12),
                      command=lambda: save_category(cat_name.get(), cat_quantity.get(), cat_price.get(), cat_window)).grid(row=3, column=0, columnspan=2, pady=10)

        def save_category(name, quantity, price, cat_window):
            try:
                quantity = int(quantity)
                price = float(price)
                categories.append({"name": name, "quantity": quantity, "price": price})
                cat_window.destroy()
            except ValueError:
                messagebox.showerror("خطأ", "الكمية أو السعر غير صحيح")

        tk.Label(window, text="نوع الصنف", font=("Arial", 12)).grid(row=0, column=0, padx=10, pady=5)
        item_type = tk.Entry(window)
        item_type.grid(row=0, column=1)
        tk.Label(window, text="الكود (اختياري)", font=("Arial", 12)).grid(row=1, column=0, padx=10, pady=5)
        code = tk.Entry(window)
        code.grid(row=1, column=1)
        tk.Button(window, text="إضافة فئة", font=("Arial", 12), command=add_category).grid(row=2, column=0, columnspan=2, pady=10)
        tk.Button(window, text="حفظ", image=self.icons.get('add', ''), compound=tk.LEFT, font=("Arial", 12),
                  command=lambda: self.save_item(window, item_type.get(), code.get(), categories)).grid(row=3, column=0, columnspan=2, pady=10)

    def save_item(self, window, item_type, code, categories):
        try:
            for category in categories:
                serials = generate_serials(category["quantity"])
                for serial in serials:
                    generate_barcode(serial)
                item_id = add_item(item_type, code, category["name"], category["quantity"], category["price"], serials)
                pdf_file = generate_serial_pdf(item_id, serials, item_type, category["name"])
            messagebox.showinfo("نجاح", "تم إضافة الأصناف بنجاح")
            window.destroy()
        except ValueError:
            messagebox.showerror("خطأ", "بيانات غير صحيحة")

    def create_invoice(self):
        window = tk.Toplevel(self.root)
        window.title("إنشاء فاتورة")
        tk.Label(window, text="نوع العميل", font=("Arial", 12)).grid(row=0, column=0, padx=10, pady=5)
        customer_type = ttk.Combobox(window, values=["نقدي", "بحساب"], state="readonly")
        customer_type.grid(row=0, column=1)
        customer_type.set("نقدي")
        tk.Label(window, text="اسم العميل", font=("Arial", 12)).grid(row=1, column=0, padx=10, pady=5)
        customer_name = tk.Entry(window)
        customer_name.grid(row=1, column=1)
        tk.Label(window, text="رقم العميل (بحساب فقط)", font=("Arial", 12)).grid(row=2, column=0, padx=10, pady=5)
        customer_id = tk.Entry(window)
        customer_id.grid(row=2, column=1)
        tk.Label(window, text="أرقام السيريال (مفصولة بفاصلة)", font=("Arial", 12)).grid(row=3, column=0, padx=10, pady=5)
        serials = tk.Entry(window)
        serials.grid(row=3, column=1)
        tk.Label(window, text="الإجمالي", font=("Arial", 12)).grid(row=4, column=0, padx=10, pady=5)
        total_amount = tk.Entry(window)
        total_amount.grid(row=4, column=1)
        tk.Label(window, text="الخصم", font=("Arial", 12)).grid(row=5, column=0, padx=10, pady=5)
        discount = tk.Entry(window)
        discount.grid(row=5, column=1)
        tk.Label(window, text="المدفوع نقدًا", font=("Arial", 12)).grid(row=6, column=0, padx=10, pady=5)
        paid_amount = tk.Entry(window)
        paid_amount.grid(row=6, column=1)
        tk.Button(window, text="حفظ", image=self.icons.get('invoice', ''), compound=tk.LEFT, font=("Arial", 12),
                  command=lambda: self.save_invoice(window, customer_type.get(), customer_name.get(), serials.get(),
                                                   total_amount.get(), discount.get(), customer_id.get(), paid_amount.get())).grid(row=7, column=0, columnspan=2, pady=10)

    def save_invoice(self, window, customer_type, customer_name, serials, total_amount, discount, customer_id, paid_amount):
        try:
            total_amount = float(total_amount)
            discount = float(discount) if discount else 0
            paid_amount = float(paid_amount) if paid_amount else 0
            customer_id = int(customer_id) if customer_id and customer_type == "بحساب" else None
            if customer_type == "نقدي" and paid_amount < (total_amount - discount):
                messagebox.showerror("خطأ", "العميل النقدي يجب أن يدفع المبلغ كاملًا")
                return
            invoice_id = add_invoice(customer_name, serials, total_amount, discount, self.current_user, customer_id, paid_amount)
            pdf_file = generate_invoice_pdf(invoice_id, customer_name, serials, total_amount, discount, paid_amount)
            messagebox.showinfo("نجاح", f"تم إنشاء الفاتورة بنجاح. PDF: {pdf_file}")
            window.destroy()
        except ValueError:
            messagebox.showerror("خطأ", "بيانات غير صحيحة")

    def add_expense(self):
        window = tk.Toplevel(self.root)
        window.title("إضافة مصروف")
        tk.Label(window, text="المبلغ", font=("Arial", 12)).grid(row=0, column=0, padx=10, pady=5)
        amount = tk.Entry(window)
        amount.grid(row=0, column=1)
        tk.Label(window, text="السبب", font=("Arial", 12)).grid(row=1, column=0, padx=10, pady=5)
        reason = tk.Entry(window)
        reason.grid(row=1, column=1)
        tk.Button(window, text="حفظ", image=self.icons.get('expense', ''), compound=tk.LEFT, font=("Arial", 12),
                  command=lambda: self.save_expense(window, amount.get(), reason.get())).grid(row=2, column=0, columnspan=2, pady=10)

    def save_expense(self, window, amount, reason):
        try:
            amount = float(amount)
            add_expense(amount, reason, self.current_user)
            messagebox.showinfo("نجاح", "تم إضافة المصروف بنجاح")
            window.destroy()
        except ValueError:
            messagebox.showerror("خطأ", "مبلغ غير صحيح")

    def view_reports(self):
        window = tk.Toplevel(self.root)
        window.title("التقارير")
        tk.Label(window, text="اختر التاريخ (YYYY-MM-DD)", font=("Arial", 12)).grid(row=0, column=0, padx=10, pady=5)
        date_entry = tk.Entry(window)
        date_entry.grid(row=0, column=1)
        tk.Button(window, text="تقرير يومي", image=self.icons.get('report', ''), compound=tk.LEFT, font=("Arial", 12),
                  command=lambda: self.show_daily_report(date_entry.get())).grid(row=1, column=0, padx=10, pady=5)
        tk.Button(window, text="تقرير المخزون", image=self.icons.get('report', ''), compound=tk.LEFT, font=("Arial", 12),
                  command=self.show_inventory_report).grid(row=1, column=1, padx=10, pady=5)

    def show_daily_report(self, date):
        sales, expenses = get_daily_report(date)
        df_sales = pd.DataFrame(sales, columns=['رقم الفاتورة', 'اسم العميل', 'أرقام السيريال', 'الإجمالي', 'الخصم', 'المستخدم', 'التاريخ', 'رقم العميل', 'المدفوع نقدًا'])
        df_expenses = pd.DataFrame(expenses, columns=['الرقم', 'المبلغ', 'السبب', 'المستخدم', 'التاريخ'])
        excel_file = f"تقرير_يومي_{date}.xlsx"
        with pd.ExcelWriter(excel_file) as writer:
            df_sales.to_excel(writer, sheet_name='المبيعات')
            df_expenses.to_excel(writer, sheet_name='المصروفات')
        messagebox.showinfo("نجاح", f"تم تصدير التقرير إلى {excel_file}")

    def show_inventory_report(self):
        items = get_inventory()
        df = pd.DataFrame(items, columns=['الرقم', 'نوع الصنف', 'الكود', 'الفئة', 'الكمية', 'السعر', 'أرقام السيريال'])
        excel_file = "تقرير_المخزون.xlsx"
        df.to_excel(excel_file, index=False)
        messagebox.showinfo("نجاح", f"تم تصدير تقرير المخزون إلى {excel_file}")

    def show_customers(self):
        window = tk.Toplevel(self.root)
        window.title("قائمة العملاء")
        tree = ttk.Treeview(window, columns=("ID", "Name", "Phone", "Address", "Balance"), show="headings")
        tree.heading("ID", text="رقم العميل")
        tree.heading("Name", text="الاسم")
        tree.heading("Phone", text="التليفون")
        tree.heading("Address", text="العنوان")
        tree.heading("Balance", text="الرصيد")
        tree.grid(row=0, column=0, padx=10, pady=10)
        customers = get_all_customers()
        for customer in customers:
            tree.insert("", "end", values=(customer.id, customer.name, customer.phone, customer.address, customer.balance))
        tk.Button(window, text="إضافة عميل", font=("Arial", 12), command=self.add_customer).grid(row=1, column=0, pady=10)
        tk.Button(window, text="إضافة دفعة", font=("Arial", 12), command=self.add_payment).grid(row=2, column=0, pady=10)
        tk.Button(window, text="عرض الدفعات", font=("Arial", 12), command=self.show_payments).grid(row=3, column=0, pady=10)

    def add_customer(self):
        window = tk.Toplevel(self.root)
        window.title("إضافة عميل")
        tk.Label(window, text="اسم العميل", font=("Arial", 12)).grid(row=0, column=0, padx=10, pady=5)
        name = tk.Entry(window)
        name.grid(row=0, column=1)
        tk.Label(window, text="رقم التليفون", font=("Arial", 12)).grid(row=1, column=0, padx=10, pady=5)
        phone = tk.Entry(window)
        phone.grid(row=1, column=1)
        tk.Label(window, text="العنوان (اختياري)", font=("Arial", 12)).grid(row=2, column=0, padx=10, pady=5)
        address = tk.Entry(window)
        address.grid(row=2, column=1)
        tk.Button(window, text="إضافة", image=self.icons.get('customer', ''), compound=tk.LEFT, font=("Arial", 12),
                  command=lambda: self.save_customer(window, name.get(), phone.get(), address.get())).grid(row=3, column=0, columnspan=2, pady=10)

    def save_customer(self, window, name, phone, address):
        try:
            add_customer(name, phone, address)
            messagebox.showinfo("نجاح", "تم إضافة العميل بنجاح")
            window.destroy()
        except sqlite3.IntegrityError:
            messagebox.showerror("خطأ", "خطأ في إضافة العميل")

    def add_payment(self):
        window = tk.Toplevel(self.root)
        window.title("إضافة دفعة")
        tk.Label(window, text="رقم العميل", font=("Arial", 12)).grid(row=0, column=0, padx=10, pady=5)
        customer_id = tk.Entry(window)
        customer_id.grid(row=0, column=1)
        tk.Label(window, text="المبلغ", font=("Arial", 12)).grid(row=1, column=0, padx=10, pady=5)
        amount = tk.Entry(window)
        amount.grid(row=1, column=1)
        tk.Button(window, text="حفظ", font=("Arial", 12),
                  command=lambda: self.save_payment(window, customer_id.get(), amount.get())).grid(row=2, column=0, columnspan=2, pady=10)

    def save_payment(self, window, customer_id, amount):
        try:
            customer_id = int(customer_id)
            amount = float(amount)
            add_payment(customer_id, amount)
            messagebox.showinfo("نجاح", "تم إضافة الدفعة بنجاح")
            window.destroy()
        except ValueError:
            messagebox.showerror("خطأ", "رقم العميل أو المبلغ غير صحيح")

    def show_payments(self):
        window = tk.Toplevel(self.root)
        window.title("سجل الدفعات")
        tk.Label(window, text="رقم العميل", font=("Arial", 12)).grid(row=0, column=0, padx=10, pady=5)
        customer_id = tk.Entry(window)
        customer_id.grid(row=0, column=1)
        tk.Button(window, text="عرض", font=("Arial", 12), command=lambda: display_payments(customer_id.get())).grid(row=0, column=2, padx=10, pady=5)
        tree = ttk.Treeview(window, columns=("ID", "CustomerID", "Amount", "Date"), show="headings")
        tree.heading("ID", text="رقم الدفعة")
        tree.heading("CustomerID", text="رقم العميل")
        tree.heading("Amount", text="المبلغ")
        tree.heading("Date", text="التاريخ")
        tree.grid(row=1, column=0, columnspan=3, padx=10, pady=10)

        def display_payments(customer_id):
            for item in tree.get_children():
                tree.delete(item)
            try:
                customer_id = int(customer_id)
                payments = get_payments(customer_id)
                for payment in payments:
                    tree.insert("", "end", values=(payment.id, payment.customer_id, payment.amount, payment.date))
            except ValueError:
                messagebox.showerror("خطأ", "رقم العميل غير صحيح")

    def manage_users(self):
        window = tk.Toplevel(self.root)
        window.title("إدارة المستخدمين")
        tk.Label(window, text="اسم المستخدم", font=("Arial", 12)).grid(row=0, column=0, padx=10, pady=5)
        username = tk.Entry(window)
        username.grid(row=0, column=1)
        tk.Label(window, text="كلمة المرور", font=("Arial", 12)).grid(row=1, column=0, padx=10, pady=5)
        password = tk.Entry(window, show="*")
        password.grid(row=1, column=1)
        tk.Label(window, text="الدور", font=("Arial", 12)).grid(row=2, column=0, padx=10, pady=5)
        role = ttk.Combobox(window, values=["مدير", "مبيعات"])
        role.grid(row=2, column=1)
        tk.Button(window, text="إضافة مستخدم", image=self.icons.get('user', ''), compound=tk.LEFT, font=("Arial", 12),
                  command=lambda: self.add_user(window, username.get(), password.get(), role.get())).grid(row=3, column=0, columnspan=2, pady=10)

    def add_user(self, window, username, password, role):
        conn = sqlite3.connect('inventory.db')
        c = conn.cursor()
        try:
            c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                      (username, hash_password(password), role))
            conn.commit()
            messagebox.showinfo("نجاح", "تم إضافة المستخدم بنجاح")
            window.destroy()
        except sqlite3.IntegrityError:
            messagebox.showerror("خطأ", "اسم المستخدم موجود")
        conn.close()
        
    def toggle_fullscreen(self, event=None):
        """Toggle between fullscreen and windowed mode"""
        is_fullscreen = self.root.attributes('-fullscreen')
        self.root.attributes('-fullscreen', not is_fullscreen)
        if is_fullscreen:
            # If exiting fullscreen, set to a reasonable size
            width = int(self.root.winfo_screenwidth() * 0.8)
            height = int(self.root.winfo_screenheight() * 0.8)
            x = int((self.root.winfo_screenwidth() - width) / 2)
            y = int((self.root.winfo_screenheight() - height) / 2)
            self.root.geometry(f"{width}x{height}+{x}+{y}")
