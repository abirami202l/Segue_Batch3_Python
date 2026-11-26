IF DB_ID('RetailPricing') IS NULL CREATE DATABASE RetailPricing;
GO
USE RetailPricing;
GO
DROP TABLE IF EXISTS dbo.price_audit, dbo.product_price;
GO
CREATE TABLE dbo.product_price (
    product_id INT PRIMARY KEY,
    product_name NVARCHAR(100) NOT NULL,
    cost_price DECIMAL(10,2) NOT NULL,
    price DECIMAL(10,2) NOT NULL CHECK (price > 0)
);
CREATE TABLE dbo.price_audit (
    audit_id INT IDENTITY PRIMARY KEY,
    product_id INT NOT NULL,
    old_price DECIMAL(10,2) NOT NULL,
    new_price DECIMAL(10,2) NOT NULL,
    status VARCHAR(10) NOT NULL DEFAULT 'Applied',
    changed_by SYSNAME NOT NULL DEFAULT ORIGINAL_LOGIN(),
    changed_at DATETIME2 NOT NULL DEFAULT SYSDATETIME()
);
GO
INSERT dbo.product_price (product_id, product_name, cost_price, price) VALUES
(1,'Keyboard',400,650),(2,'Mouse',150,300),(3,'Monitor',6000,8500),(4,'USB Cable',40,99);
GO
