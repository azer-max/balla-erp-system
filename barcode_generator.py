import barcode
from barcode.writer import ImageWriter
import os

def generate_barcode(serial, output_dir="barcodes"):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    ean = barcode.get('ean13', serial.zfill(13))  # EAN-13 يحتاج 13 رقم، نزود صفر
    filename = os.path.join(output_dir, f"barcode_{serial}")
    ean.save(filename, options={"write_text": False})
    return f"{filename}.png"