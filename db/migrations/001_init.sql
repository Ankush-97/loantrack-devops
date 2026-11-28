CREATE TABLE IF NOT EXISTS loans (
    id SERIAL PRIMARY KEY,
    borrower_name TEXT NOT NULL,
    loan_amount NUMERIC(14,2) NOT NULL,
    property_city TEXT,
    status TEXT NOT NULL DEFAULT 'PENDING',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

INSERT INTO loans (borrower_name, loan_amount, property_city, status) VALUES
    ('Rahul Sharma', 4500000.00, 'Mumbai', 'APPROVED'),
    ('Priya Patel', 3250000.00, 'Bangalore', 'PENDING'),
    ('Amit Verma', 6800000.00, 'Pune', 'APPROVED'),
    ('Sneha Reddy', 2900000.00, 'Hyderabad', 'UNDER_REVIEW'),
    ('Vikram Singh', 5150000.00, 'Delhi', 'APPROVED');
