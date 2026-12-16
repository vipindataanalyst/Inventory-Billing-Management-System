-- ============================================================================
-- PROJECT #13: INVENTORY BILLING & POS SYSTEM (MYSQL SCHEMA & SEED DATA)
-- ============================================================================

CREATE DATABASE IF NOT EXISTS inventory_billing_db;
USE inventory_billing_db;

CREATE TABLE IF NOT EXISTS products (
    sku_id VARCHAR(15) PRIMARY KEY,
    item_name VARCHAR(80) NOT NULL,
    category VARCHAR(40) NOT NULL,
    unit_price DECIMAL(10, 2) NOT NULL,
    stock_qty INT NOT NULL DEFAULT 0,
    reorder_level INT NOT NULL DEFAULT 10
);

CREATE TABLE IF NOT EXISTS bills (
    invoice_no VARCHAR(25) PRIMARY KEY,
    customer_name VARCHAR(80) NOT NULL,
    customer_phone VARCHAR(20),
    payment_mode VARCHAR(30) NOT NULL,
    subtotal DECIMAL(12, 2) NOT NULL,
    discount_amount DECIMAL(10, 2) DEFAULT 0.00,
    gst_amount DECIMAL(10, 2) NOT NULL,
    grand_total DECIMAL(12, 2) NOT NULL,
    bill_date DATETIME NOT NULL
);

CREATE TABLE IF NOT EXISTS bill_items (
    item_id INT AUTO_INCREMENT PRIMARY KEY,
    invoice_no VARCHAR(25) NOT NULL,
    sku_id VARCHAR(15) NOT NULL,
    quantity INT NOT NULL,
    unit_price DECIMAL(10, 2) NOT NULL,
    line_total DECIMAL(12, 2) NOT NULL,
    FOREIGN KEY (invoice_no) REFERENCES bills(invoice_no),
    FOREIGN KEY (sku_id) REFERENCES products(sku_id)
);

INSERT INTO products (sku_id, item_name, category, unit_price, stock_qty, reorder_level) VALUES
('SKU-101', 'Mechanical Keyboard',    'Peripherals',  2500.00, 38, 10),
('SKU-104', '27" 4K IPS Monitor',     'Displays',    18000.00, 14,  8),
('SKU-108', 'USB-C Docking Hub',      'Accessories',  1200.00, 52, 15),
('SKU-109', 'HD Webcam 1080p',        'Peripherals',  2850.00,  3, 10),
('SKU-112', 'Wireless Ergo Mouse',    'Peripherals',   950.00, 44, 12),
('SKU-115', 'NVMe SSD 1TB',           'Storage',      5600.00,  4, 10),
('SKU-118', 'Laptop Cooling Pad',     'Accessories',  1150.00, 29, 10),
('SKU-121', 'Wi-Fi 6 Dual-Band Router','Networking',  3400.00,  5, 10);
