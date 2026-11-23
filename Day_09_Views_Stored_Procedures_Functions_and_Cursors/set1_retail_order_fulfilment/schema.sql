IF DB_ID('RetailFulfilment') IS NULL CREATE DATABASE RetailFulfilment;
GO
USE RetailFulfilment;
GO
DROP TABLE IF EXISTS dbo.FollowUps, dbo.OrderLines, dbo.Orders, dbo.Products, dbo.Suppliers, dbo.Customers;
DROP TYPE IF EXISTS dbo.OrderLineType;
GO
CREATE TABLE dbo.Customers (CustomerID INT IDENTITY PRIMARY KEY, CustomerName NVARCHAR(100) NOT NULL, Email NVARCHAR(100));
CREATE TABLE dbo.Suppliers (SupplierID INT IDENTITY PRIMARY KEY, SupplierName NVARCHAR(100) NOT NULL);
CREATE TABLE dbo.Products (
    ProductID INT IDENTITY PRIMARY KEY,
    ProductName NVARCHAR(100) NOT NULL,
    CostPrice DECIMAL(10,2) NOT NULL,
    UnitPrice DECIMAL(10,2) NOT NULL,
    SupplierID INT NOT NULL REFERENCES dbo.Suppliers(SupplierID),
    StockQty INT NOT NULL CHECK (StockQty >= 0),
    ReorderLevel INT NOT NULL DEFAULT 10
);
CREATE TABLE dbo.Orders (
    OrderID INT IDENTITY PRIMARY KEY,
    OrderNumber VARCHAR(20) NULL,
    CustomerID INT NOT NULL REFERENCES dbo.Customers(CustomerID),
    OrderDate DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
    Status VARCHAR(20) NOT NULL DEFAULT 'Pending',
    TaxRate DECIMAL(4,2) NOT NULL DEFAULT 0.18
);
CREATE TABLE dbo.OrderLines (
    OrderLineID INT IDENTITY PRIMARY KEY,
    OrderID INT NOT NULL REFERENCES dbo.Orders(OrderID),
    ProductID INT NOT NULL REFERENCES dbo.Products(ProductID),
    Qty INT NOT NULL CHECK (Qty > 0),
    UnitPrice DECIMAL(10,2) NOT NULL
);
CREATE TABLE dbo.FollowUps (
    FollowUpID INT IDENTITY PRIMARY KEY,
    OrderID INT NOT NULL REFERENCES dbo.Orders(OrderID),
    CreatedAt DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
    Note NVARCHAR(200) NOT NULL
);
GO
INSERT dbo.Customers (CustomerName, Email) VALUES ('Asha Rao','asha@example.com'),('Ravi Kumar','ravi@example.com'),('Meena Iyer','meena@example.com');
INSERT dbo.Suppliers (SupplierName) VALUES ('Alpha Traders'),('Beta Supplies');
INSERT dbo.Products (ProductName, CostPrice, UnitPrice, SupplierID, StockQty, ReorderLevel) VALUES
('Keyboard',400,650,1,50,10),('Mouse',150,300,1,8,10),('Monitor',6000,8500,2,5,5),('USB Cable',40,99,2,200,20);
INSERT dbo.Orders (OrderNumber, CustomerID, OrderDate, Status) VALUES
('ORD-000001',1,DATEADD(DAY,-6,SYSDATETIME()),'Pending'),
('ORD-000002',2,DATEADD(DAY,-4,SYSDATETIME()),'Pending'),
('ORD-000003',3,DATEADD(DAY,-1,SYSDATETIME()),'Pending'),
('ORD-000004',1,DATEADD(DAY,-8,SYSDATETIME()),'Shipped');
INSERT dbo.OrderLines (OrderID, ProductID, Qty, UnitPrice) VALUES (1,1,2,650),(1,4,5,99),(2,3,1,8500),(3,2,3,300),(4,1,1,650);
GO
