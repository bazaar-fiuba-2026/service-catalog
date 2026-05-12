SELECT id, product_id, changed_by, changed_at, previous_value, new_value, reason
FROM product_audit_log
WHERE product_id = %s
ORDER BY changed_at DESC;
