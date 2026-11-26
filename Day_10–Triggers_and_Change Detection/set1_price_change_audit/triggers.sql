USE RetailPricing;
GO
CREATE OR ALTER TRIGGER dbo.trg_product_price_guard
ON dbo.product_price
INSTEAD OF UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    INSERT dbo.price_audit (product_id, old_price, new_price, status)
    SELECT i.product_id, d.price, i.price, 'Rejected'
    FROM inserted i
    JOIN deleted d ON d.product_id = i.product_id
    WHERE i.price < i.cost_price;
    UPDATE p
    SET p.product_name = i.product_name,
        p.cost_price = i.cost_price,
        p.price = i.price
    FROM dbo.product_price p
    JOIN inserted i ON i.product_id = p.product_id
    WHERE i.price >= i.cost_price;
END;
GO
CREATE OR ALTER TRIGGER dbo.trg_product_price_audit
ON dbo.product_price
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    INSERT dbo.price_audit (product_id, old_price, new_price, status)
    SELECT i.product_id, d.price, i.price, 'Applied'
    FROM inserted i
    JOIN deleted d ON d.product_id = i.product_id
    WHERE i.price <> d.price;
END;
GO
CREATE OR ALTER TRIGGER dbo.trg_price_audit_immutable
ON dbo.price_audit
INSTEAD OF UPDATE, DELETE
AS
BEGIN
    THROW 50001, 'price_audit is append-only.', 1;
END;
GO
