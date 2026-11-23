USE RetailDB;
GO
SELECT p.ProductId, p.ProductName, p.Category, p.Stock,
       (SELECT AVG(CAST(p2.Stock AS DECIMAL(10,2))) FROM dbo.Products p2
        WHERE p2.Category = p.Category) AS CategoryAvgStock
FROM dbo.Products p
WHERE p.Stock < (SELECT AVG(CAST(p2.Stock AS DECIMAL(10,2)))
                 FROM dbo.Products p2
                 WHERE p2.Category = p.Category)      
ORDER BY p.Category, p.Stock;
GO

WITH ProductSales AS (
    SELECT p.ProductId, p.ProductName, p.Category,
           SUM(ol.Qty * ol.UnitPrice) AS TotalSales
    FROM dbo.Products p
    JOIN dbo.OrderLines ol ON ol.ProductId = p.ProductId
    JOIN dbo.Orders o      ON o.OrderId = ol.OrderId AND o.Status <> 'CANCELLED'
    GROUP BY p.ProductId, p.ProductName, p.Category
),
Ranked AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY Category ORDER BY TotalSales DESC) AS SalesRank
    FROM ProductSales
)
SELECT Category, SalesRank, ProductName, TotalSales
FROM Ranked
WHERE SalesRank <= 3
ORDER BY Category, SalesRank;
GO

WITH Monthly AS (
    SELECT ol.ProductId, p.ProductName,
           DATEFROMPARTS(YEAR(o.OrderDate), MONTH(o.OrderDate), 1) AS MonthStart,
           SUM(ol.Qty * ol.UnitPrice) AS Sales
    FROM dbo.OrderLines ol
    JOIN dbo.Orders o   ON o.OrderId = ol.OrderId AND o.Status <> 'CANCELLED'
    JOIN dbo.Products p ON p.ProductId = ol.ProductId
    GROUP BY ol.ProductId, p.ProductName, DATEFROMPARTS(YEAR(o.OrderDate), MONTH(o.OrderDate), 1)
)
SELECT ProductName, MonthStart, Sales,
       LAG(Sales)  OVER (PARTITION BY ProductId ORDER BY MonthStart) AS PrevMonthSales,
       Sales - LAG(Sales) OVER (PARTITION BY ProductId ORDER BY MonthStart) AS MoMChange,
       CAST(100.0 * (Sales - LAG(Sales) OVER (PARTITION BY ProductId ORDER BY MonthStart))
            / NULLIF(LAG(Sales) OVER (PARTITION BY ProductId ORDER BY MonthStart), 0) AS DECIMAL(10,1)) AS MoMPercent,
       LEAD(Sales) OVER (PARTITION BY ProductId ORDER BY MonthStart) AS NextMonthSales
FROM Monthly
ORDER BY ProductName, MonthStart;