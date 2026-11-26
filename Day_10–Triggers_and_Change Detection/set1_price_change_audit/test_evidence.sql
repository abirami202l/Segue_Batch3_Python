USE RetailPricing;
GO
SELECT * FROM dbo.product_price;
GO
UPDATE dbo.product_price SET price = 700 WHERE product_id = 1;
SELECT * FROM dbo.product_price WHERE product_id = 1;
SELECT * FROM dbo.price_audit;
GO
UPDATE dbo.product_price SET price = 350 WHERE product_id = 1;
SELECT * FROM dbo.product_price WHERE product_id = 1;
SELECT * FROM dbo.price_audit;
GO
UPDATE dbo.product_price SET price = price * 0.7 WHERE product_id IN (1, 2, 3, 4);
SELECT * FROM dbo.product_price;
SELECT * FROM dbo.price_audit ORDER BY audit_id;
GO
UPDATE dbo.product_price SET price = price WHERE product_id = 2;
SELECT COUNT(*) AS AuditRows FROM dbo.price_audit;
GO
BEGIN TRY
    DELETE FROM dbo.price_audit;
END TRY
BEGIN CATCH
    SELECT ERROR_NUMBER() AS ErrorNumber, ERROR_MESSAGE() AS ErrorMessage;
END CATCH;
GO
BEGIN TRY
    UPDATE dbo.price_audit SET new_price = 1;
END TRY
BEGIN CATCH
    SELECT ERROR_NUMBER() AS ErrorNumber, ERROR_MESSAGE() AS ErrorMessage;
END CATCH;
GO
