INSERT INTO product_audit_log (product_id, changed_by, previous_value, new_value, reason)
VALUES (%s, %s, %s, %s, %s)
RETURNING id, product_id, changed_by, changed_at, previous_value, new_value, reason;
