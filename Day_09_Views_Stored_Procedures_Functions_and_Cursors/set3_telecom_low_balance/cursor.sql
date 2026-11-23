USE TelecomPrepaid;
GO
CREATE OR ALTER PROCEDURE dbo.usp_LowBalance_Cursor
    @Threshold DECIMAL(10,2) = 50
AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @SubscriberID INT, @Balance DECIMAL(10,2);
    DECLARE c CURSOR LOCAL FAST_FORWARD FOR
        SELECT SubscriberID, Balance FROM dbo.Subscribers
        WHERE SubscriberType = 'Prepaid' AND Balance < @Threshold;
    OPEN c;
    FETCH NEXT FROM c INTO @SubscriberID, @Balance;
    WHILE @@FETCH_STATUS = 0
    BEGIN
        INSERT dbo.Notifications (SubscriberID, Message)
        VALUES (@SubscriberID, CONCAT('Low balance: ', @Balance, '. Please recharge.'));
        FETCH NEXT FROM c INTO @SubscriberID, @Balance;
    END;
    CLOSE c;
    DEALLOCATE c;
END;
GO
CREATE OR ALTER PROCEDURE dbo.usp_LowBalance_SetBased
    @Threshold DECIMAL(10,2) = 50
AS
BEGIN
    SET NOCOUNT ON;
    INSERT dbo.Notifications (SubscriberID, Message)
    SELECT SubscriberID, CONCAT('Low balance: ', Balance, '. Please recharge.')
    FROM dbo.Subscribers
    WHERE SubscriberType = 'Prepaid' AND Balance < @Threshold;
END;
GO
TRUNCATE TABLE dbo.Notifications;
DECLARE @t0 DATETIME2 = SYSDATETIME(), @cursorMs INT, @setMs INT, @cursorRows INT, @setRows INT;
EXEC dbo.usp_LowBalance_Cursor;
SET @cursorMs = DATEDIFF(MILLISECOND, @t0, SYSDATETIME());
SELECT @cursorRows = COUNT(*) FROM dbo.Notifications;
TRUNCATE TABLE dbo.Notifications;
SET @t0 = SYSDATETIME();
EXEC dbo.usp_LowBalance_SetBased;
SET @setMs = DATEDIFF(MILLISECOND, @t0, SYSDATETIME());
SELECT @setRows = COUNT(*) FROM dbo.Notifications;
SELECT 'Cursor' AS Method, @cursorMs AS Milliseconds, @cursorRows AS RowsInserted
UNION ALL
SELECT 'Set-based', @setMs, @setRows;
GO
