USE RetailFulfilment;
GO
CREATE OR ALTER VIEW dbo.vw_order_summary AS
SELECT o.OrderID, o.OrderNumber, c.CustomerName, o.OrderDate, o.Status,
       COUNT(ol.OrderLineID) AS LineCount,
       SUM(ol.Qty) AS TotalQty,
       SUM(ol.Qty * ol.UnitPrice) AS OrderValue
FROM dbo.Orders o
JOIN dbo.Customers c ON c.CustomerID = o.CustomerID
LEFT JOIN dbo.OrderLines ol ON ol.OrderID = o.OrderID
GROUP BY o.OrderID, o.OrderNumber, c.CustomerName, o.OrderDate, o.Status;
GO
CREATE OR ALTER VIEW dbo.vw_low_stock AS
SELECT ProductID, ProductName, StockQty, ReorderLevel, ReorderLevel - StockQty AS Shortfall
FROM dbo.Products
WHERE StockQty <= ReorderLevel;
GO
CREATE OR ALTER VIEW dbo.vw_pending_orders AS
SELECT OrderID, OrderNumber, CustomerID, OrderDate, Status
FROM dbo.Orders
WHERE Status = 'Pending'
WITH CHECK OPTION;
GO
SELECT * FROM dbo.vw_order_summary;
SELECT * FROM dbo.vw_low_stock;
GO
UPDATE dbo.vw_pending_orders SET OrderDate = SYSDATETIME() WHERE OrderID = 3;
GO
BEGIN TRY
    UPDATE dbo.vw_pending_orders SET Status = 'Shipped' WHERE OrderID = 3;
END TRY
BEGIN CATCH
    SELECT ERROR_NUMBER() AS ErrorNumber, ERROR_MESSAGE() AS ErrorMessage;
END CATCH;
GO
BEGIN TRY
    INSERT dbo.vw_pending_orders (OrderNumber, CustomerID, Status) VALUES ('ORD-000099', 1, 'Cancelled');
END TRY
BEGIN CATCH
    SELECT ERROR_NUMBER() AS ErrorNumber, ERROR_MESSAGE() AS ErrorMessage;
END CATCH;
GO
