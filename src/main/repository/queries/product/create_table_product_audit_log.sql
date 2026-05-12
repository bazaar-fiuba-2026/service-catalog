CREATE TABLE IF NOT EXISTS product_audit_log (
    id SERIAL PRIMARY KEY,
    product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    changed_by VARCHAR(255) NOT NULL,
    changed_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    previous_value JSONB,
    new_value JSONB NOT NULL,
    reason TEXT
);

CREATE INDEX IF NOT EXISTS idx_product_audit_log_product_changed_at
    ON product_audit_log (product_id, changed_at DESC);
