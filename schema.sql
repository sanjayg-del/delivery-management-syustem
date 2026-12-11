-- Delivery Management System - Database
CREATE DATABASE IF NOT EXISTS delivery_db DEFAULT CHARACTER SET utf8mb4;
USE delivery_db;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    phone VARCHAR(15) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    role ENUM('admin', 'delivery') NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS orders (
    id INT AUTO_INCREMENT PRIMARY KEY,
    customer_name VARCHAR(100) NOT NULL,
    address TEXT NOT NULL,
    phone VARCHAR(15) NOT NULL,
    items TEXT NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    status ENUM('Pending','Assigned','Picked Up','Out for Delivery','Delivered') DEFAULT 'Pending',
    payment_received BOOLEAN DEFAULT FALSE,
    assigned_to INT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (assigned_to) REFERENCES users(id) ON DELETE SET NULL
);

-- Customer paakura menu
CREATE TABLE IF NOT EXISTS menu_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    category VARCHAR(50) NOT NULL DEFAULT 'Others',
    price DECIMAL(10,2) NOT NULL,
    emoji VARCHAR(10) DEFAULT '🍽️',
    available BOOLEAN DEFAULT TRUE
);
