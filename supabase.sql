-- 1. Create the claims table
CREATE TABLE claims (
    id SERIAL PRIMARY KEY,
    customer TEXT NOT NULL,
    amount NUMERIC(10, 2) NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    paid BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 2. Insert initial seed records
INSERT INTO claims (customer, amount, status, paid)
VALUES 
    ('Ali', 5000, 'pending', FALSE),
    ('Sara', 12000, 'approved', FALSE);

-- 3. Verify records
SELECT * FROM claims;