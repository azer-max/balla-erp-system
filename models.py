class Item:
    def __init__(self, id, item_type, code, category, quantity, price, serials):
        self.id = id
        self.item_type = item_type
        self.code = code
        self.category = category
        self.quantity = quantity
        self.price = price
        self.serials = serials

class Invoice:
    def __init__(self, invoice_id, customer_name, serials, total_amount, discount, user, date, customer_id, paid_amount):
        self.invoice_id = invoice_id
        self.customer_name = customer_name
        self.serials = serials
        self.total_amount = total_amount
        self.discount = discount
        self.user = user
        self.date = date
        self.customer_id = customer_id
        self.paid_amount = paid_amount

class Expense:
    def __init__(self, id, amount, reason, user, date):
        self.id = id
        self.amount = amount
        self.reason = reason
        self.user = user
        self.date = date

class User:
    def __init__(self, username, password, role):
        self.username = username
        self.password = password
        self.role = role

class Customer:
    def __init__(self, id, name, phone, address, balance):
        self.id = id
        self.name = name
        self.phone = phone
        self.address = address
        self.balance = balance

class Payment:
    def __init__(self, id, customer_id, amount, date):
        self.id = id
        self.customer_id = customer_id
        self.amount = amount
        self.date = date