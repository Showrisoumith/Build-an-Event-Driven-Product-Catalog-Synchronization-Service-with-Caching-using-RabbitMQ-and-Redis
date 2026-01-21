CREATE TABLE IF NOT EXISTS products_read_model (
    id VARCHAR(255) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS processed_events (
    correlation_id VARCHAR(255) PRIMARY KEY,
    event_type VARCHAR(255) NOT NULL,
    processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO products_read_model (id, name, price) VALUES
('prod-001', 'Laptop Pro 15', 1500.00),
('prod-002', 'Mechanical Keyboard', 120.50),
('prod-003', 'Wireless Mouse', 45.00),
('prod-004', 'USB-C Hub', 75.25),
('prod-005', 'Monitor 27-inch', 300.00)
ON CONFLICT (id) DO NOTHING;
