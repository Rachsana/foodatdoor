SET FOREIGN_KEY_CHECKS = 0;
-- Create database
CREATE DATABASE IF NOT EXISTS food_delivery;
USE food_delivery;


DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS menu_items;
DROP TABLE IF EXISTS users;

-- procedures
DROP PROCEDURE IF EXISTS update_order_status_proc;

-- Table for menu items
CREATE TABLE IF NOT EXISTS menu_items (
    item_id INT AUTO_INCREMENT PRIMARY KEY,
    item_name VARCHAR(100) NOT NULL UNIQUE,
    price DECIMAL(10, 2) NOT NULL,
    category VARCHAR(50) DEFAULT 'Main Course',
    description TEXT,
    available BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_item_name (item_name),
    INDEX idx_category (category),
    INDEX idx_available (available)
);



-- Table for orders
CREATE TABLE IF NOT EXISTS orders (
    order_id INT AUTO_INCREMENT PRIMARY KEY,
    user_name VARCHAR(100) NOT NULL,
    total_price DECIMAL(10, 2) NOT NULL,
    status ENUM('pending', 'in_progress', 'out_for_delivery', 'delivered', 'cancelled') DEFAULT 'pending',
    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    delivery_address TEXT,
    phone_number VARCHAR(15),
    INDEX idx_status (status),
    INDEX idx_order_date (order_date)
);

-- Table for order items (many-to-many relationship)
CREATE TABLE IF NOT EXISTS order_items (
    order_item_id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    food_item VARCHAR(100) NOT NULL,
    quantity INT NOT NULL DEFAULT 1,
    price DECIMAL(10, 2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE,
    INDEX idx_order_id (order_id),
    CHECK (quantity > 0),
    CHECK (price >= 0)
);

-- Insert sample menu items
INSERT INTO menu_items (item_name, price, category, description) VALUES
-- Starters
('Paneer Tikka', 180.00, 'Starters', 'Grilled cottage cheese marinated in spices'),
('Chicken Wings', 220.00, 'Starters', 'Spicy chicken wings with dipping sauce'),
('Spring Rolls', 120.00, 'Starters', 'Crispy vegetable spring rolls'),
('French Fries', 100.00, 'Starters', 'Golden crispy potato fries'),

-- Main Course
('Pizza', 250.00, 'Main Course', 'Cheese pizza with toppings'),
('Burger', 150.00, 'Main Course', 'Classic veg/chicken burger'),
('Pasta', 200.00, 'Main Course', 'Creamy Italian pasta'),
('Biryani', 280.00, 'Main Course', 'Aromatic rice with chicken/veg'),
('Noodles', 180.00, 'Main Course', 'Hakka style noodles'),
('Fried Rice', 170.00, 'Main Course', 'Stir-fried rice with vegetables'),

-- Desserts
('Ice Cream', 80.00, 'Desserts', 'Assorted flavors'),
('Brownie', 120.00, 'Desserts', 'Chocolate brownie with ice cream'),
('Gulab Jamun', 60.00, 'Desserts', 'Traditional Indian sweet'),

-- Beverages
('Coke', 40.00, 'Beverages', 'Chilled soft drink'),
('Coffee', 60.00, 'Beverages', 'Hot coffee'),
('Mango Shake', 90.00, 'Beverages', 'Fresh mango milkshake'),
('Water Bottle', 20.00, 'Beverages', 'Mineral water');

-- Insert sample orders for testing
INSERT INTO orders (user_name, total_price, status, delivery_address, phone_number) VALUES
('User_test123', 530.00, 'delivered', '123 Main St, Mumbai', '9876543210'),
('User_test456', 370.00, 'out_for_delivery', '456 Park Ave, Mumbai', '9876543211'),
('User_test789', 620.00, 'in_progress', '789 Lake Rd, Mumbai', '9876543212');

-- Insert sample order items
INSERT INTO order_items (order_id, food_item, quantity, price) VALUES
(1, 'Pizza', 2, 250.00),
(1, 'Coke', 2, 40.00),
(2, 'Burger', 1, 150.00),
(2, 'Pasta', 1, 200.00),
(2, 'Water Bottle', 1, 20.00),
(3, 'Biryani', 2, 280.00),
(3, 'Paneer Tikka', 1, 180.00);

-- View to get order summary
CREATE OR REPLACE VIEW order_summary AS
SELECT 
    o.order_id,
    o.user_name,
    o.total_price,
    o.status,
    o.order_date,
    COUNT(oi.order_item_id) as total_items,
    GROUP_CONCAT(CONCAT(oi.food_item, ' (', oi.quantity, ')') SEPARATOR ', ') as items
FROM orders o
LEFT JOIN order_items oi ON o.order_id = oi.order_id
GROUP BY o.order_id;

-- Stored procedure to update order status
DELIMITER //
CREATE PROCEDURE update_order_status_proc(
    IN p_order_id INT,
    IN p_status VARCHAR(50)
)
BEGIN
    UPDATE orders 
    SET status = p_status, updated_at = CURRENT_TIMESTAMP
    WHERE order_id = p_order_id;
END //
DELIMITER ;
SET FOREIGN_KEY_CHECKS = 1;