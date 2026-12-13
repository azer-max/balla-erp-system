# Balla ERP

Desktop inventory and sales app (Tkinter). Items, invoices, expenses, customers, payments, users, and daily reports. Data is a local SQLite file, `inventory.db`.

## Run

From `/Volumes/mac/projects` (the folder name is the Python package):

```bash
python3 -m venv "balla erp system/.venv"
source "balla erp system/.venv/bin/activate"
pip install -r "balla erp system/requirements.txt"
python -m "balla erp system.main"
```

## Algorithm

1. `main.py` opens Tk and `InventoryApp`.
2. Login checks `users` in SQLite (`database.py`). Passwords are hashed in `utils.py`.
3. After login the menu calls: add item, create invoice, add expense, customers, payments, reports, or manage users.
4. Saving an invoice writes `sales` (customer, serials, total, discount, paid amount). Stock rows live in `inventory`.
5. Reports read those tables for a daily report and an inventory report.
6. `barcode_generator.py` and `pdf_generator.py` build barcode images and PDFs from the same records.

## Stack

- Python, Tkinter, SQLite
- ReportLab, Pillow, python-barcode, pandas, openpyxl
