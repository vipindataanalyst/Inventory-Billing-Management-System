"""
Project #13: Inventory Billing & POS Management System (Python + Tkinter + MySQL)
Features: Live Stock Tracking, Cart Management, 18% GST Calculation, ACID Stock Deduction & Receipt Export
"""

from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import mysql.connector
from mysql.connector import Error

# Update with your local MySQL credentials
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "your_mysql_password",
    "database": "inventory_billing_db",
}

PAYMENT_MODES = ["UPI / QR Instant Pay", "Credit / Debit Card", "Cash", "Net Banking"]


class InventoryBillingApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Inventory Billing & POS System — Python Tkinter + MySQL")
        self.root.geometry("1340x740")
        self.root.configure(bg="#0F172A")

        self.products_map = {}
        self.cart_items = []

        # Customer & Entry Variables
        self.invoice_no_var = tk.StringVar(value=self._generate_invoice_no())
        self.cust_name_var = tk.StringVar()
        self.cust_phone_var = tk.StringVar()
        self.pay_mode_var = tk.StringVar(value=PAYMENT_MODES[0])
        self.selected_sku_var = tk.StringVar()
        self.stock_info_var = tk.StringVar(value="Select a SKU to view price & stock")
        self.qty_var = tk.StringVar(value="1")
        self.discount_var = tk.StringVar(value="0")

        # Summary Variables
        self.subtotal_var = tk.StringVar(value="₹0.00")
        self.taxable_var = tk.StringVar(value="₹0.00")
        self.cgst_var = tk.StringVar(value="₹0.00")
        self.sgst_var = tk.StringVar(value="₹0.00")
        self.grand_total_var = tk.StringVar(value="₹0.00")

        self._build_ui()
        self.load_inventory()

    @staticmethod
    def _generate_invoice_no() -> str:
        return f"INV-{datetime.now().strftime('%Y%m%d-%H%M%S')}"

    def _get_connection(self):
        return mysql.connector.connect(**DB_CONFIG)

    def _build_ui(self):
        # Header Bar
        header = tk.Frame(self.root, bg="#1E293B", height=66)
        header.pack(fill=tk.X, padx=14, pady=(12, 8))
        tk.Label(
            header,
            text="INVENTORY BILLING & POS MANAGEMENT SYSTEM",
            font=("Segoe UI", 17, "bold"),
            fg="#F8FAFC",
            bg="#1E293B",
        ).pack(side=tk.LEFT, padx=16, pady=12)
        tk.Label(
            header,
            text="Python Tkinter + MySQL  |  Automated GST & Stock Control",
            font=("Segoe UI", 10, "bold"),
            fg="#06B6D4",
            bg="#1E293B",
        ).pack(side=tk.RIGHT, padx=16)

        container = tk.Frame(self.root, bg="#0F172A")
        container.pack(fill=tk.BOTH, expand=True, padx=14, pady=(0, 12))

        # Left Panel: Customer & Product Entry
        left_panel = tk.LabelFrame(
            container,
            text=" Customer & Product Entry ",
            font=("Segoe UI", 11, "bold"),
            fg="#F8FAFC",
            bg="#162033",
            padx=12,
            pady=10,
        )
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))

        entries = [
            ("Invoice Number", self.invoice_no_var, True),
            ("Customer / Company Name", self.cust_name_var, False),
            ("Customer Phone", self.cust_phone_var, False),
        ]
        for lbl, var, readonly in entries:
            tk.Label(left_panel, text=lbl, font=("Segoe UI", 9, "bold"), fg="#94A3B8", bg="#162033").pack(anchor="w", pady=(4, 1))
            state = "readonly" if readonly else "normal"
            tk.Entry(
                left_panel, textvariable=var, state=state, font=("Segoe UI", 10),
                bg="#0B1220", fg="#F8FAFC", readonlybackground="#0B1220",
                insertbackground="#F8FAFC", relief=tk.FLAT, width=32
            ).pack(fill=tk.X, ipady=4, pady=(0, 4))

        tk.Label(left_panel, text="Payment Mode", font=("Segoe UI", 9, "bold"), fg="#94A3B8", bg="#162033").pack(anchor="w", pady=(4, 1))
        ttk.Combobox(left_panel, textvariable=self.pay_mode_var, values=PAYMENT_MODES, state="readonly", width=30).pack(fill=tk.X, pady=(0, 6))

        tk.Label(left_panel, text="Select Product (SKU)", font=("Segoe UI", 9, "bold"), fg="#94A3B8", bg="#162033").pack(anchor="w", pady=(4, 1))
        self.sku_combo = ttk.Combobox(left_panel, textvariable=self.selected_sku_var, state="readonly", width=30)
        self.sku_combo.pack(fill=tk.X, pady=(0, 4))
        self.sku_combo.bind("<<ComboboxSelected>>", self.on_sku_change)

        tk.Label(left_panel, textvariable=self.stock_info_var, font=("Segoe UI", 9, "bold"), fg="#10B981", bg="#162033").pack(anchor="w", pady=(2, 6))

        tk.Label(left_panel, text="Billing Quantity", font=("Segoe UI", 9, "bold"), fg="#94A3B8", bg="#162033").pack(anchor="w", pady=(2, 1))
        tk.Entry(
            left_panel, textvariable=self.qty_var, font=("Segoe UI", 10),
            bg="#0B1220", fg="#F8FAFC", insertbackground="#F8FAFC", relief=tk.FLAT
        ).pack(fill=tk.X, ipady=4, pady=(0, 6))

        tk.Label(left_panel, text="Discount Amount (INR)", font=("Segoe UI", 9, "bold"), fg="#94A3B8", bg="#162033").pack(anchor="w", pady=(2, 1))
        disc_entry = tk.Entry(
            left_panel, textvariable=self.discount_var, font=("Segoe UI", 10),
            bg="#0B1220", fg="#F59E0B", insertbackground="#F8FAFC", relief=tk.FLAT
        )
        disc_entry.pack(fill=tk.X, ipady=4, pady=(0, 10))
        disc_entry.bind("<KeyRelease>", lambda _e: self.recalculate_totals())

        btn_row = tk.Frame(left_panel, bg="#162033")
        btn_row.pack(fill=tk.X, pady=4)
        tk.Button(
            btn_row, text="+ Add to Cart", command=self.add_to_cart, bg="#10B981", fg="white",
            font=("Segoe UI", 9, "bold"), relief=tk.FLAT, width=15, pady=6
        ).pack(side=tk.LEFT, padx=(0, 4))
        tk.Button(
            btn_row, text="Remove Item", command=self.remove_selected_cart_item, bg="#EF4444", fg="white",
            font=("Segoe UI", 9, "bold"), relief=tk.FLAT, width=14, pady=6
        ).pack(side=tk.RIGHT)

        # Middle Panel: Cart Table (Top) + Live Stock Table (Bottom)
        mid_panel = tk.Frame(container, bg="#0F172A")
        mid_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        cart_frame = tk.LabelFrame(
            mid_panel, text=" Current Invoice Cart ", font=("Segoe UI", 11, "bold"),
            fg="#F8FAFC", bg="#162033", padx=10, pady=8
        )
        cart_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 8))

        cart_cols = ("sku", "name", "qty", "rate", "total")
        self.cart_tree = ttk.Treeview(cart_frame, columns=cart_cols, show="headings", height=8)
        for col, title, w in [
            ("sku", "SKU", 85),
            ("name", "Product Description", 210),
            ("qty", "Qty", 60),
            ("rate", "Unit Price (INR)", 105),
            ("total", "Line Total (INR)", 115),
        ]:
            self.cart_tree.heading(col, text=title)
            self.cart_tree.column(col, width=w, anchor="w")
        self.cart_tree.pack(fill=tk.BOTH, expand=True)

        inv_frame = tk.LabelFrame(
            mid_panel, text=" Live Product Inventory (MySQL Table: products) ", font=("Segoe UI", 11, "bold"),
            fg="#F8FAFC", bg="#162033", padx=10, pady=8
        )
        inv_frame.pack(fill=tk.BOTH, expand=True)

        inv_cols = ("sku", "name", "category", "price", "stock", "status")
        self.inv_tree = ttk.Treeview(inv_frame, columns=inv_cols, show="headings", height=8)
        for col, title, w in [
            ("sku", "SKU", 80),
            ("name", "Item Name", 185),
            ("category", "Category", 105),
            ("price", "Price (INR)", 90),
            ("stock", "Stock", 65),
            ("status", "Status", 85),
        ]:
            self.inv_tree.heading(col, text=title)
            self.inv_tree.column(col, width=w, anchor="w")
        self.inv_tree.pack(fill=tk.BOTH, expand=True)

        # Right Panel: GST Bill Summary & Actions
        right_panel = tk.LabelFrame(
            container, text=" Tax Invoice & GST Summary ", font=("Segoe UI", 11, "bold"),
            fg="#F8FAFC", bg="#162033", padx=14, pady=12
        )
        right_panel.pack(side=tk.RIGHT, fill=tk.Y)

        summary_rows = [
            ("Items Subtotal:", self.subtotal_var, "#F8FAFC"),
            ("Net Taxable Value:", self.taxable_var, "#F8FAFC"),
            ("CGST @ 9.0%:", self.cgst_var, "#94A3B8"),
            ("SGST @ 9.0%:", self.sgst_var, "#94A3B8"),
            ("GRAND TOTAL:", self.grand_total_var, "#10B981"),
        ]
        for idx, (label_txt, var, col) in enumerate(summary_rows):
            row_f = tk.Frame(right_panel, bg="#0B1220", padx=10, pady=8)
            row_f.pack(fill=tk.X, pady=4)
            font_sz = 12 if idx == 4 else 10
            tk.Label(row_f, text=label_txt, font=("Segoe UI", font_sz, "bold"), fg="#94A3B8", bg="#0B1220").pack(side=tk.LEFT)
            tk.Label(row_f, textvariable=var, font=("Segoe UI", font_sz, "bold"), fg=col, bg="#0B1220").pack(side=tk.RIGHT)

        tk.Button(
            right_panel, text="Generate Bill & Update Stock", command=self.checkout_bill,
            bg="#10B981", fg="white", font=("Segoe UI", 10, "bold"), relief=tk.FLAT, width=28, pady=10
        ).pack(pady=(18, 6))
        tk.Button(
            right_panel, text="Export Receipt (.TXT)", command=self.export_receipt_txt,
            bg="#3B82F6", fg="white", font=("Segoe UI", 10, "bold"), relief=tk.FLAT, width=28, pady=8
        ).pack(pady=6)
        tk.Button(
            right_panel, text="Reset New Invoice", command=self.reset_invoice,
            bg="#475569", fg="white", font=("Segoe UI", 10, "bold"), relief=tk.FLAT, width=28, pady=8
        ).pack(pady=6)

    def load_inventory(self):
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT sku_id, item_name, category, unit_price, stock_qty, reorder_level FROM products ORDER BY sku_id")
            rows = cursor.fetchall()
            self.products_map.clear()
            self.inv_tree.delete(*self.inv_tree.get_children())
            sku_choices = []
            for sku, name, cat, price, stock, reorder in rows:
                self.products_map[sku] = {
                    "name": name,
                    "category": cat,
                    "price": float(price),
                    "stock": int(stock),
                    "reorder": int(reorder),
                }
                status = "Low Stock" if stock < reorder else "In Stock"
                self.inv_tree.insert("", tk.END, values=(sku, name, cat, f"{price:,.2f}", stock, status))
                sku_choices.append(f"{sku} - {name}")
            self.sku_combo["values"] = sku_choices
            if sku_choices:
                self.sku_combo.current(0)
                self.on_sku_change()
            cursor.close()
            conn.close()
        except Error as err:
            messagebox.showerror("MySQL Connection Error", f"Unable to load inventory:\n{err}")

    def on_sku_change(self, _event=None):
        selection = self.selected_sku_var.get()
        if not selection:
            return
        sku = selection.split(" - ")[0]
        prod = self.products_map.get(sku)
        if prod:
            self.stock_info_var.set(f"Rate: ₹{prod['price']:,.2f}  |  Available: {prod['stock']} Units")

    def add_to_cart(self):
        selection = self.selected_sku_var.get()
        if not selection:
            return
        sku = selection.split(" - ")[0]
        prod = self.products_map.get(sku)
        try:
            qty = int(self.qty_var.get())
            if qty <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Invalid Quantity", "Enter a valid positive integer quantity.")
            return

        if qty > prod["stock"]:
            messagebox.showwarning("Insufficient Stock", f"Only {prod['stock']} units available for {sku}.")
            return

        for item in self.cart_items:
            if item["sku"] == sku:
                if item["qty"] + qty > prod["stock"]:
                    messagebox.showwarning("Stock Limit", "Total cart quantity exceeds available stock.")
                    return
                item["qty"] += qty
                item["total"] = round(item["qty"] * item["rate"], 2)
                self._refresh_cart_ui()
                return

        self.cart_items.append({
            "sku": sku,
            "name": prod["name"],
            "qty": qty,
            "rate": prod["price"],
            "total": round(qty * prod["price"], 2),
        })
        self._refresh_cart_ui()

    def remove_selected_cart_item(self):
        selected = self.cart_tree.focus()
        if not selected:
            return
        vals = self.cart_tree.item(selected, "values")
        if vals:
            self.cart_items = [item for item in self.cart_items if item["sku"] != vals[0]]
            self._refresh_cart_ui()

    def _refresh_cart_ui(self):
        self.cart_tree.delete(*self.cart_tree.get_children())
        for item in self.cart_items:
            self.cart_tree.insert(
                "", tk.END,
                values=(item["sku"], item["name"], item["qty"], f"{item['rate']:,.2f}", f"{item['total']:,.2f}")
            )
        self.recalculate_totals()

    def recalculate_totals(self):
        subtotal = sum(item["total"] for item in self.cart_items)
        try:
            discount = max(0.0, float(self.discount_var.get() or 0.0))
        except ValueError:
            discount = 0.0
        taxable = max(0.0, subtotal - discount)
        cgst = round(taxable * 0.09, 2)
        sgst = round(taxable * 0.09, 2)
        grand_total = round(taxable + cgst + sgst, 2)

        self.subtotal_var.set(f"₹{subtotal:,.2f}")
        self.taxable_var.set(f"₹{taxable:,.2f}")
        self.cgst_var.set(f"₹{cgst:,.2f}")
        self.sgst_var.set(f"₹{sgst:,.2f}")
        self.grand_total_var.set(f"₹{grand_total:,.2f}")
        return subtotal, discount, taxable, cgst, sgst, grand_total

    def checkout_bill(self):
        if not self.cart_items:
            messagebox.showwarning("Empty Cart", "Add at least one item to generate a bill.")
            return
        cust_name = self.cust_name_var.get().strip() or "Walk-in Customer"
        cust_phone = self.cust_phone_var.get().strip() or "N/A"
        subtotal, discount, taxable, cgst, sgst, grand_total = self.recalculate_totals()
        gst_total = round(cgst + sgst, 2)

        conn = None
        try:
            conn = self._get_connection()
            conn.start_transaction()
            cursor = conn.cursor()

            cursor.execute(
                "INSERT INTO bills (invoice_no, customer_name, customer_phone, payment_mode, "
                "subtotal, discount_amount, gst_amount, grand_total, bill_date) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, NOW())",
                (
                    self.invoice_no_var.get(),
                    cust_name,
                    cust_phone,
                    self.pay_mode_var.get(),
                    subtotal,
                    discount,
                    gst_total,
                    grand_total,
                ),
            )

            for item in self.cart_items:
                cursor.execute(
                    "INSERT INTO bill_items (invoice_no, sku_id, quantity, unit_price, line_total) "
                    "VALUES (%s, %s, %s, %s, %s)",
                    (self.invoice_no_var.get(), item["sku"], item["qty"], item["rate"], item["total"]),
                )
                cursor.execute(
                    "UPDATE products SET stock_qty = stock_qty - %s WHERE sku_id = %s AND stock_qty >= %s",
                    (item["qty"], item["sku"], item["qty"]),
                )

            conn.commit()
            cursor.close()
            messagebox.showinfo(
                "Invoice Generated",
                f"Bill {self.invoice_no_var.get()} saved!\nGrand Total: ₹{grand_total:,.2f}\nStock updated in MySQL.",
            )
            self.load_inventory()
            self.reset_invoice()
        except Error as err:
            if conn:
                conn.rollback()
            messagebox.showerror("Transaction Failed", f"Database rollback executed:\n{err}")
        finally:
            if conn and conn.is_connected():
                conn.close()

    def export_receipt_txt(self):
        if not self.cart_items:
            messagebox.showwarning("Empty Cart", "No items in cart to export.")
            return
        filepath = filedialog.asksaveasfilename(
            defaultextension=".txt",
            initialfile=f"{self.invoice_no_var.get()}.txt",
            filetypes=[("Text Receipt", "*.txt")],
        )
        if not filepath:
            return
        subtotal, discount, taxable, cgst, sgst, grand_total = self.recalculate_totals()
        lines = [
            "====================================================",
            "                 TAX INVOICE RECEIPT                ",
            "====================================================",
            f"Invoice No : {self.invoice_no_var.get()}",
            f"Date       : {datetime.now().strftime('%d-%b-%Y %I:%M %p')}",
            f"Customer   : {self.cust_name_var.get().strip() or 'Walk-in Customer'}",
            f"Payment    : {self.pay_mode_var.get()}",
            "----------------------------------------------------",
            f"{'SKU':<10}{'Item':<22}{'Qty':>5}{'Total (INR)':>15}",
            "----------------------------------------------------",
        ]
        for item in self.cart_items:
            lines.append(f"{item['sku']:<10}{item['name'][:20]:<22}{item['qty']:>5}{item['total']:>15,.2f}")
        lines.extend([
            "----------------------------------------------------",
            f"{'Subtotal:':<35}{subtotal:>17,.2f}",
            f"{'Discount:':<35}{-discount:>17,.2f}",
            f"{'Taxable Value:':<35}{taxable:>17,.2f}",
            f"{'CGST (9%):':<35}{cgst:>17,.2f}",
            f"{'SGST (9%):':<35}{sgst:>17,.2f}",
            "====================================================",
            f"{'GRAND TOTAL (INR):':<35}{grand_total:>17,.2f}",
            "====================================================",
        ])
        with open(filepath, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        messagebox.showinfo("Receipt Saved", f"Receipt exported to:\n{filepath}")

    def reset_invoice(self):
        self.cart_items.clear()
        self.cust_name_var.set("")
        self.cust_phone_var.set("")
        self.qty_var.set("1")
        self.discount_var.set("0")
        self.invoice_no_var.set(self._generate_invoice_no())
        self._refresh_cart_ui()


if __name__ == "__main__":
    root = tk.Tk()
    app = InventoryBillingApp(root)
    root.mainloop()
