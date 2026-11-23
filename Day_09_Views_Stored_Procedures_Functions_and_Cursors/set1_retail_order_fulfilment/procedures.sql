USE RetailFulfilment;
GO
DROP PROCEDURE IF EXISTS dbo.usp_PlaceOrder;
DROP TYPE IF EXISTS dbo.OrderLineType;
GO
CREATE TYPE dbo.OrderLineType AS TABLE (ProductID INT NOT NULL PRIMARY KEY, Qty INT NOT NULL CHECK (Qty > 0));
GO
CREATE PROCEDURE dbo.usp_PlaceOrder
    @CustomerID INT,
    @Lines dbo.OrderLineType READONLY,
    @OrderNumber VARCHAR(20) OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;
    BEGIN TRY
        IF NOT EXISTS (SELECT 1 FROM dbo.Customers WHERE CustomerID = @CustomerID)
            THROW 50001, 'Customer not found.', 1;
        IF NOT EXISTS (SELECT 1 FROM @Lines)
            THROW 50002, 'Order has no lines.', 1;
        IF EXISTS (SELECT 1 FROM @Lines l LEFT JOIN dbo.Products p ON p.ProductID = l.ProductID WHERE p.ProductID IS NULL)
            THROW 50003, 'Unknown product in order.', 1;
        BEGIN TRANSACTION;
        IF EXISTS (
            SELECT 1 FROM @Lines l
            JOIN dbo.Products p WITH (UPDLOCK, HOLDLOCK) ON p.ProductID = l.ProductID
            WHERE p.StockQty < l.Qty)
            THROW 50004, 'Insufficient stock.', 1;
        DECLARE @OrderID INT;
        INSERT dbo.Orders (CustomerID, OrderDate, Status) VALUES (@CustomerID, SYSDATETIME(), 'Pending');
        SET @OrderID = SCOPE_IDENTITY();
        SET @OrderNumber = 'ORD-' + RIGHT('000000' + CAST(@OrderID AS VARCHAR(10)), 6);
        UPDATE dbo.Orders SET OrderNumber = @OrderNumber WHERE OrderID = @OrderID;
        INSERT dbo.OrderLines (OrderID, ProductID, Qty, UnitPrice)
        SELECT @OrderID, l.ProductID, l.Qty, p.UnitPrice
        FROM @Lines l JOIN dbo.Products p ON p.ProductID = l.ProductID;
        UPDATE p SET p.StockQty = p.StockQty - l.Qty
        FROM dbo.Products p JOIN @Lines l ON l.ProductID = p.ProductID;
        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        SET @OrderNumber = NULL;
        THROW;
    END CATCH
END;
GO
CREATE OR ALTER FUNCTION dbo.fn_OrderTotalWithTax (@OrderID INT)
RETURNS DECIMAL(12,2)
AS
BEGIN
    DECLARE @Total DECIMAL(12,2);
    SELECT @Total = SUM(ol.Qty * ol.UnitPrice) * (1 + o.TaxRate)
    FROM dbo.Orders o
    JOIN dbo.OrderLines ol ON ol.OrderID = o.OrderID
    WHERE o.OrderID = @OrderID
    GROUP BY o.TaxRate;
    RETURN ISNULL(@Total, 0);
END;
GO
CREATE OR ALTER FUNCTION dbo.fn_CustomerOrders (@CustomerID INT)
RETURNS TABLE
AS
RETURN
(
    SELECT o.OrderID, o.OrderNumber, o.OrderDate, o.Status,
           CAST(ISNULL(SUM(ol.Qty * ol.UnitPrice), 0) * (1 + o.TaxRate) AS DECIMAL(12,2)) AS TotalWithTax
    FROM dbo.Orders o
    LEFT JOIN dbo.OrderLines ol ON ol.OrderID = o.OrderID
    WHERE o.CustomerID = @CustomerID
    GROUP BY o.OrderID, o.OrderNumber, o.OrderDate, o.Status, o.TaxRate
);
GO
DECLARE @Lines dbo.OrderLineType, @No VARCHAR(20);
INSERT @Lines VALUES (1, 2), (4, 10);
EXEC dbo.usp_PlaceOrder @CustomerID = 1, @Lines = @Lines, @OrderNumber = @No OUTPUT;
SELECT @No AS OrderNumber;
GO
DECLARE @Lines dbo.OrderLineType, @No VARCHAR(20);
INSERT @Lines VALUES (3, 999);
BEGIN TRY
    EXEC dbo.usp_PlaceOrder @CustomerID = 1, @Lines = @Lines, @OrderNumber = @No OUTPUT;
END TRY
BEGIN CATCH
    SELECT ERROR_MESSAGE() AS ErrorMessage;
END CATCH;
GO
SELECT OrderID, OrderNumber, dbo.fn_OrderTotalWithTax(OrderID) AS TotalWithTax FROM dbo.Orders;
SELECT * FROM dbo.fn_CustomerOrders(1);
GO
