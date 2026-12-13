from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
import os

def generate_serial_pdf(item_id, serials, item_type, category):
    pdf_file = f"serials_{item_id}.pdf"
    c = canvas.Canvas(pdf_file, pagesize=A4)
    c.setFont("Helvetica", 12)
    y = 800
    c.drawString(50, y, "اسم المحل: متجر الباله")
    c.drawString(50, y-20, "رقم التليفون: +20 111 222 3333")
    if os.path.exists("icons/logo.png"):
        c.drawImage(ImageReader("icons/logo.png"), 450, y-30, width=50, height=50)
    y -= 60
    c.drawString(50, y, f"أرقام السيريال لـ {item_type} - الفئة: {category}")
    y -= 20
    for serial in serials:
        c.drawString(50, y, serial)
        barcode_file = f"barcodes/barcode_{serial}.png"
        if os.path.exists(barcode_file):
            c.drawImage(ImageReader(barcode_file), 200, y-10, width=100, height=30)
        y -= 40
        if y < 50:
            c.showPage()
            y = 800
    c.save()
    return pdf_file

def generate_invoice_pdf(invoice_id, customer_name, serials, total_amount, discount, paid_amount):
    pdf_file = f"invoice_{invoice_id}.pdf"
    c = canvas.Canvas(pdf_file, pagesize=A4)
    c.setFont("Helvetica", 12)
    y = 800
    c.drawString(50, y, "اسم المحل: متجر الباله")
    c.drawString(50, y-20, "رقم التليفون: +20 111 222 3333")
    if os.path.exists("icons/logo.png"):
        c.drawImage(ImageReader("icons/logo.png"), 450, y-30, width=50, height=50)
    y -= 60
    c.drawString(50, y, f"فاتورة رقم #{invoice_id}")
    c.drawString(50, y-20, f"العميل: {customer_name}")
    y -= 40
    c.drawString(50, y, "الأصناف:")
    y -= 20
    for serial in serials.split(','):
        c.drawString(50, y, serial)
        barcode_file = f"barcodes/barcode_{serial}.png"
        if os.path.exists(barcode_file):
            c.drawImage(ImageReader(barcode_file), 200, y-10, width=100, height=30)
        y -= 40
    y -= 20
    c.drawString(50, y, f"الإجمالي: {total_amount} جنيه")
    c.drawString(50, y-20, f"الخصم: {discount} جنيه")
    c.drawString(50, y-40, f"المدفوع نقدًا: {paid_amount} جنيه")
    c.drawString(50, y-60, f"المتبقي: {total_amount - discount - paid_amount} جنيه")
    c.save()
    return pdf_file