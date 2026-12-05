-- Неразрушающая проверка: все действия откатываются.
BEGIN;
DO $$
DECLARE t text; f text; k text;
BEGIN
    FOREACH t IN ARRAY ARRAY['customers', 'products', 'orders', 'order_items']
    LOOP
        BEGIN
            EXECUTE format('INSERT INTO hw01.%I SELECT * FROM hw01.%I LIMIT 1', t, t);
            RAISE EXCEPTION 'Primary key not enforced: %', t;
        EXCEPTION WHEN unique_violation THEN
            RAISE NOTICE 'PASS primary key: %', t;
        END;
    END LOOP;
    FOR t, f, k IN SELECT * FROM (VALUES
        ('orders', 'customer_id', 'order_id'),
        ('order_items', 'order_id', 'order_item_id'),
        ('order_items', 'product_id', 'order_item_id')
    ) AS v(table_name, fk_name, key_name)
    LOOP
        BEGIN
            EXECUTE format('UPDATE hw01.%I SET %I = -1 WHERE %I = 1', t, f, k);
            RAISE EXCEPTION 'Foreign key not enforced: %.%', t, f;
        EXCEPTION WHEN foreign_key_violation THEN
            RAISE NOTICE 'PASS foreign key: %.%', t, f;
        END;
    END LOOP;
    BEGIN
        UPDATE hw01.order_items SET quantity = 0 WHERE order_item_id = 1;
        RAISE EXCEPTION 'Quantity check not enforced';
    EXCEPTION WHEN check_violation THEN
        RAISE NOTICE 'PASS check quantity > 0';
    END;
END $$;
ROLLBACK;
