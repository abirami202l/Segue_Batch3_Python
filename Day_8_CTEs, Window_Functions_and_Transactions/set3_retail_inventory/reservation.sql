IF DB_ID('RetailDB') IS NULL CREATE DATABASE RetailDB;
GO
USE RetailDB;
GO
DROP PROCEDURE IF EXISTS dbo.usp_PlaceOrder;
DROP PROCEDURE IF EXISTS dbo.usp_ReleaseOrder;
DROP TYPE IF EXISTS dbo.OrderLineType;
DROP TABLE IF EXISTS dbo.OrderLines; DROP TABLE IF EXISTS dbo.Orders; DROP TABLE IF EXISTS dbo.Products;
GO
CREATE TABLE dbo.Products (
    ProductId INT PRIMARY KEY, ProductName NVARCHAR(50) NOT NULL, Category NVARCHAR(30) NOT NULL,
    Stock INT NOT NULL CHECK (Stock >= 0), Price DECIMAL(10,2) NOT NULL);
CREATE TABLE dbo.Orders (
    OrderId INT IDENTITY PRIMARY KEY, CustomerId INT NOT NULL,
    OrderDate DATE NOT NULL DEFAULT CAST(SYSDATETIME() AS DATE),
    Status VARCHAR(12) NOT NULL DEFAULT 'PLACED' CHECK (Status IN ('PLACED','PAID','CANCELLED')));
CREATE TABLE dbo.OrderLines (
    OrderLineId INT IDENTITY PRIMARY KEY, OrderId INT NOT NULL REFERENCES dbo.Orders,
    ProductId INT NOT NULL REFERENCES dbo.Products, Qty INT NOT NULL CHECK (Qty > 0), UnitPrice DECIMAL(10,2) NOT NULL);
CREATE TYPE dbo.OrderLineType AS TABLE (ProductId INT PRIMARY KEY, Qty INT NOT NULL CHECK (Qty > 0));  -- PK => no duplicate products
GO
INSERT dbo.Products VALUES
 (1,'Laptop','Electronics',15,55000),(2,'Phone','Electronics',8,30000),
 (3,'Headphones','Electronics',40,3000),(4,'Tablet','Electronics',5,25000),
 (5,'Novel','Books',60,400),(6,'Cookbook','Books',12,600),
 (7,'Textbook','Books',25,900),(8,'Comic','Books',80,250);

INSERT dbo.Orders (CustomerId, OrderDate, Status) VALUES
 (11,'2026-08-05','PAID'),(12,'2026-08-20','PAID'),(13,'2026-09-03','PAID'),
 (14,'2026-09-18','PAID'),(15,'2026-10-07','PAID'),(16,'2026-10-22','PAID');
INSERT dbo.OrderLines (OrderId, ProductId, Qty, UnitPrice)
SELECT v.OrderId, v.ProductId, v.Qty, p.Price
FROM (VALUES (1,1,2),(1,5,10),(2,3,5),(2,5,4),(2,8,12),
             (3,1,1),(3,2,3),(3,6,2),(3,5,6),
             (4,3,10),(4,2,1),(4,7,5),(4,8,8),
             (5,1,3),(5,4,2),(5,3,7),(5,5,9),
             (6,2,2),(6,4,1),(6,7,4),(6,6,3),(6,8,20),(6,1,1)) AS v(OrderId,ProductId,Qty)
JOIN dbo.Products p ON p.ProductId = v.ProductId;
GO

CREATE PROCEDURE dbo.usp_PlaceOrder
    @CustomerId INT, @Lines dbo.OrderLineType READONLY, @OrderId INT OUTPUT
AS
BEGIN
    SET NOCOUNT ON; SET XACT_ABORT ON;
    BEGIN TRY
        BEGIN TRAN;
        UPDATE p SET p.Stock = p.Stock - l.Qty
        FROM dbo.Products p WITH (UPDLOCK, ROWLOCK)
        JOIN @Lines l ON l.ProductId = p.ProductId
        WHERE p.Stock >= l.Qty;

        IF @@ROWCOUNT <> (SELECT COUNT(*) FROM @Lines)
            THROW 50020, 'Insufficient stock for one or more products. Order rolled back.', 1;

        INSERT dbo.Orders (CustomerId) VALUES (@CustomerId);
        SET @OrderId = SCOPE_IDENTITY();

        INSERT dbo.OrderLines (OrderId, ProductId, Qty, UnitPrice)
        SELECT @OrderId, l.ProductId, l.Qty, p.Price
        FROM @Lines l JOIN dbo.Products p ON p.ProductId = l.ProductId;

        COMMIT TRAN;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRAN;
        SET @OrderId = NULL;
        THROW;
    END CATCH
END
GO

CREATE PROCEDURE dbo.usp_ReleaseOrder @OrderId INT
AS
BEGIN
    SET NOCOUNT ON; SET XACT_ABORT ON;
    BEGIN TRAN;
    IF NOT EXISTS (SELECT 1 FROM dbo.Orders WITH (UPDLOCK) WHERE OrderId=@OrderId AND Status='PLACED')
        THROW 50021, 'Order not found or not in PLACED state.', 1;
    UPDATE p SET p.Stock = p.Stock + ol.Qty
    FROM dbo.Products p JOIN dbo.OrderLines ol ON ol.ProductId = p.ProductId
    WHERE ol.OrderId = @OrderId;
    UPDATE dbo.Orders SET Status='CANCELLED' WHERE OrderId=@OrderId;
    COMMIT TRAN;
END
GO

DECLARE @oid INT, @lines dbo.OrderLineType;

PRINT '== Demo A: successful order (2 Laptop, 3 Headphones) ==';
INSERT @lines VALUES (1,2),(3,3);
SELECT ProductId, Stock FROM dbo.Products WHERE ProductId IN (1,3,4);    
EXEC dbo.usp_PlaceOrder 101, @lines, @oid OUTPUT;
SELECT @oid AS NewOrderId;
SELECT ProductId, Stock FROM dbo.Products WHERE ProductId IN (1,3,4);     

PRINT '== Demo B: insufficient stock -> proof of rollback ==';
DECLARE @ordersBefore INT = (SELECT COUNT(*) FROM dbo.Orders),
        @linesBefore  INT = (SELECT COUNT(*) FROM dbo.OrderLines);
DELETE @lines;
INSERT @lines VALUES (3,5),(4,6);          
BEGIN TRY
    EXEC dbo.usp_PlaceOrder 102, @lines, @oid OUTPUT;
END TRY
BEGIN CATCH
    SELECT ERROR_NUMBER() AS ErrNo, ERROR_MESSAGE() AS ErrMsg;
END CATCH
SELECT ProductId, Stock FROM dbo.Products WHERE ProductId IN (3,4);        
SELECT @ordersBefore AS OrdersBefore, COUNT(*) AS OrdersAfter FROM dbo.Orders;
SELECT @linesBefore  AS LinesBefore,  COUNT(*) AS LinesAfter  FROM dbo.OrderLines;

PRINT '== Demo C: payment failed -> release stock ==';
DECLARE @firstOrder INT = (SELECT MAX(OrderId) FROM dbo.Orders);   
EXEC dbo.usp_ReleaseOrder @OrderId = @firstOrder;
SELECT ProductId, Stock FROM dbo.Products WHERE ProductId IN (1,3);        
SELECT OrderId, Status FROM dbo.Orders WHERE OrderId = @firstOrder;        
