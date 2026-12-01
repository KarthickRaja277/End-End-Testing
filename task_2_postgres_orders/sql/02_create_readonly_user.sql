
BEGIN
    IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'assistant_readonly') THEN
        CREATE ROLE assistant_readonly LOGIN PASSWORD 'change_this_password';
    END IF;
END
$$;

ALTER ROLE assistant_readonly SET default_transaction_read_only = on;
GRANT CONNECT ON DATABASE orders_db TO assistant_readonly;
GRANT USAGE ON SCHEMA public TO assistant_readonly;
GRANT SELECT ON TABLE orders, order_items TO assistant_readonly;
REVOKE INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER ON TABLE orders, order_items FROM assistant_readonly;
