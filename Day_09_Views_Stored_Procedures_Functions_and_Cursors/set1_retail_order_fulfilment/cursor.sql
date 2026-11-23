USE RetailFulfilment;
GO
CREATE OR ALTER PROCEDURE dbo.usp_FollowUp_Cursor
AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @OrderID INT, @OrderDate DATETIME2;
    DECLARE c CURSOR LOCAL FAST_FORWARD FOR
        SELECT o.OrderID, o.OrderDate
        FROM dbo.Orders o
        WHERE o.Status = 'Pending'
          AND o.OrderDate < DATEADD(DAY, -3, SYSDATETIME())
          AND NOT EXISTS (SELECT 1 FROM dbo.FollowUps f WHERE f.OrderID = o.OrderID);
    OPEN c;
    FETCH NEXT FROM c INTO @OrderID, @OrderDate;
    WHILE @@FETCH_STATUS = 0
    BEGIN
        INSERT dbo.FollowUps (OrderID, Note)
        VALUES (@OrderID, CONCAT('Pending for ', DATEDIFF(DAY, @OrderDate, SYSDATETIME()), ' days'));
        FETCH NEXT FROM c INTO @OrderID, @OrderDate;
    END;
    CLOSE c;
    DEALLOCATE c;
END;
GO
CREATE OR ALTER PROCEDURE dbo.usp_FollowUp_SetBased
AS
BEGIN
    SET NOCOUNT ON;
    INSERT dbo.FollowUps (OrderID, Note)
    SELECT o.OrderID, CONCAT('Pending for ', DATEDIFF(DAY, o.OrderDate, SYSDATETIME()), ' days')
    FROM dbo.Orders o
    WHERE o.Status = 'Pending'
      AND o.OrderDate < DATEADD(DAY, -3, SYSDATETIME())
      AND NOT EXISTS (SELECT 1 FROM dbo.FollowUps f WHERE f.OrderID = o.OrderID);
END;
GO
DELETE FROM dbo.FollowUps;
DECLARE @t0 DATETIME2 = SYSDATETIME();
EXEC dbo.usp_FollowUp_Cursor;
SELECT 'Cursor' AS Method, DATEDIFF(MICROSECOND, @t0, SYSDATETIME()) AS Microseconds, COUNT(*) AS RowsInserted FROM dbo.FollowUps;
DELETE FROM dbo.FollowUps;
SET @t0 = SYSDATETIME();
EXEC dbo.usp_FollowUp_SetBased;
SELECT 'Set-based' AS Method, DATEDIFF(MICROSECOND, @t0, SYSDATETIME()) AS Microseconds, COUNT(*) AS RowsInserted FROM dbo.FollowUps;
GO
