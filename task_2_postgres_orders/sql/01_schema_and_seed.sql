-- Run this file as a PostgreSQL database owner/admin against orders_db.
CREATE TABLE IF NOT EXISTS orders (
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    order_date DATE NOT NULL,
    status VARCHAR(30) NOT NULL,
    shipped_at DATE,
    delivery_status VARCHAR(60) NOT NULL,
    shipping_city VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS order_items (
    order_item_id SERIAL PRIMARY KEY,
    order_id INTEGER NOT NULL REFERENCES orders(order_id) ON DELETE CASCADE,
    product_name VARCHAR(150) NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price NUMERIC(10,2) NOT NULL CHECK (unit_price >= 0),
    UNIQUE (order_id, product_name)
);

INSERT INTO orders (order_id, customer_id, user_id, order_date, status, shipped_at, delivery_status, shipping_city)
VALUES
(1042, 3, 1, '2025-03-08', 'shipped', '2025-03-12', 'Out for delivery', 'Chennai'),
(1043, 3, 1, '2025-03-10', 'processing', NULL, 'Preparing for shipment', 'Chennai'),
(1044, 4, 1, '2025-03-11', 'delivered', '2025-03-12', 'Delivered', 'Bengaluru'),
(1045, 5, 1, '2025-03-12', 'shipped', '2025-03-14', 'In transit', 'Mumbai'),
(1046, 6, 1, '2025-03-13', 'cancelled', NULL, 'Cancelled', 'Hyderabad'),
(1047, 7, 1, '2025-03-14', 'delivered', '2025-03-15', 'Delivered', 'Pune'),
(1048, 8, 1, '2025-03-15', 'shipped', '2025-03-17', 'In transit', 'Coimbatore'),
(1049, 9, 1, '2025-03-16', 'processing', NULL, 'Preparing for shipment', 'Delhi'),
(1050, 10, 1, '2025-03-17', 'shipped', '2025-03-19', 'Out for delivery', 'Chennai'),
(1051, 11, 1, '2025-03-18', 'delivered', '2025-03-19', 'Delivered', 'Jaipur'),
(1052, 20, 2, '2025-03-19', 'shipped', '2025-03-21', 'In transit', 'Kochi'),
(1053, 21, 2, '2025-03-20', 'processing', NULL, 'Preparing for shipment', 'Kolkata'),
(1054, 22, 2, '2025-03-21', 'delivered', '2025-03-22', 'Delivered', 'Chennai'),
(1055, 23, 2, '2025-03-22', 'shipped', '2025-03-24', 'Out for delivery', 'Mysuru'),
(1056, 24, 2, '2025-03-23', 'cancelled', NULL, 'Cancelled', 'Ahmedabad'),
(1057, 25, 2, '2025-03-24', 'delivered', '2025-03-25', 'Delivered', 'Surat'),
(1058, 26, 2, '2025-03-25', 'shipped', '2025-03-27', 'In transit', 'Madurai'),
(1059, 27, 2, '2025-03-26', 'processing', NULL, 'Preparing for shipment', 'Noida'),
(1060, 28, 2, '2025-03-27', 'shipped', '2025-03-29', 'In transit', 'Chennai'),
(1061, 29, 2, '2025-03-28', 'delivered', '2025-03-29', 'Delivered', 'Lucknow')
ON CONFLICT (order_id) DO NOTHING;

INSERT INTO order_items (order_id, product_name, quantity, unit_price)
SELECT order_id, 'Sample product ' || (order_id - 1041), 1 + (order_id % 3), 499.00 + (order_id % 5) * 100
FROM orders
ON CONFLICT (order_id, product_name) DO NOTHING;


CREATE INDEX IF NOT EXISTS idx_orders_owner_order ON orders(user_id, order_id);
CREATE INDEX IF NOT EXISTS idx_orders_owner_customer ON orders(user_id, customer_id);
