# Inventory Billing & POS Management System (Python + Tkinter + MySQL)

A desktop **Point-of-Sale (POS), Inventory Control & GST Billing System** built using **Python**, **Tkinter GUI**, and **MySQL** to manage product stock levels, generate itemized tax invoices (CGST + SGST), automatically deduct sold inventory using ACID transactions, flag low-stock SKUs, and export printable customer receipts.

## Application Preview
![Inventory Billing System Desktop UI](inventory_billing_tkinter_preview.png)

## Key Features
- **Real-Time POS Cart & GST Billing:** Add multiple SKUs to an active invoice cart with automatic calculation of item subtotals, loyalty discounts, **9% CGST + 9% SGST (18% GST)**, and grand payable totals.
- **Automated MySQL Stock Deduction:** Saving an invoice inserts records into `bills` and `bill_items` while atomically deducting sold quantities from the `products` table inside a single MySQL transaction.
- **Low-Stock Reorder Alerts:** Highlights products falling below the reorder threshold (`< 10 units`) in real time so store managers can restock proactively.
- **Live Inventory Directory:** Displays real-time product pricing, categories, available quantities, and stock status (`In Stock` / `Low Stock`).
- **Printable Receipt Export:** Generates and exports formatted `.txt` tax invoice receipts for customer handover or thermal/A4 printing.

## Database Schema (`inventory_billing_db`)
| Table Name | Primary Role | Key Columns |
| :--- | :--- | :--- |
| **`products`** | Master product catalog & live stock | `sku_id` (PK), `item_name`, `category`, `unit_price`, `stock_qty`, `reorder_level` |
| **`bills`** | Invoice headers & tax totals | `invoice_no` (PK), `customer_name`, `customer_phone`, `payment_mode`, `subtotal`, `discount`, `gst_amount`, `grand_total`, `bill_date` |
| **`bill_items`** | Line-item purchase breakdown | `item_id` (PK), `invoice_no` (FK), `sku_id` (FK), `quantity`, `unit_price`, `line_total` |

## How to Run Locally
1. Install the MySQL connector package: `pip install mysql-connector-python`
2. Run `inventory_billing_schema.sql` in MySQL Workbench or CLI to create `inventory_billing_db` and load sample products.
3. Update `DB_CONFIG` in `inventory_billing_system.py` with your local MySQL username and password.
4. Launch the desktop POS application: `python inventory_billing_system.py`

## Repository Files
- `README.md` – Project documentation, features, schema, and setup instructions
- `inventory_billing_tkinter_preview.png` – High-resolution desktop POS & billing GUI preview
- `inventory_billing_system.py` – Complete Python Tkinter + MySQL billing and inventory application
- `inventory_billing_schema.sql` – MySQL relational schema and sample product inventory data

## Tech Stack
- **Python 3** (`tkinter`, `ttk`, `datetime`, `messagebox`, `filedialog`)
- **MySQL 8.0** (`mysql-connector-python` with ACID transaction commits)
