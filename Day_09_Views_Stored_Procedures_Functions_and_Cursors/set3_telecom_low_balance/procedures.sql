USE TelecomPrepaid;
GO
CREATE OR ALTER PROCEDURE dbo.usp_Recharge
    @SubscriberID INT,
    @PlanID INT,
    @Amount DECIMAL(10,2),
    @NewBalance DECIMAL(10,2) OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;
    BEGIN TRY
        IF @Amount IS NULL OR @Amount <= 0 THROW 50001, 'Amount must be positive.', 1;
        DECLARE @Price DECIMAL(10,2), @Days INT;
        SELECT @Price = Price, @Days = ValidityDays FROM dbo.Plans WHERE PlanID = @PlanID;
        IF @Price IS NULL THROW 50002, 'Plan not found.', 1;
        IF @Amount < @Price THROW 50003, 'Amount is less than plan price.', 1;
        BEGIN TRANSACTION;
        IF NOT EXISTS (SELECT 1 FROM dbo.Subscribers WITH (UPDLOCK, HOLDLOCK) WHERE SubscriberID = @SubscriberID AND SubscriberType = 'Prepaid')
            THROW 50004, 'Prepaid subscriber not found.', 1;
        UPDATE dbo.Subscribers
        SET Balance = Balance + @Amount,
            PlanID = @PlanID,
            ValidTill = DATEADD(DAY, @Days, CASE WHEN ValidTill IS NULL OR ValidTill < CAST(SYSDATETIME() AS DATE) THEN CAST(SYSDATETIME() AS DATE) ELSE ValidTill END)
        WHERE SubscriberID = @SubscriberID;
        INSERT dbo.Recharges (SubscriberID, PlanID, Amount) VALUES (@SubscriberID, @PlanID, @Amount);
        SELECT @NewBalance = Balance FROM dbo.Subscribers WHERE SubscriberID = @SubscriberID;
        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        SET @NewBalance = NULL;
        THROW;
    END CATCH
END;
GO
CREATE OR ALTER FUNCTION dbo.fn_ValidityDaysLeft (@SubscriberID INT)
RETURNS INT
AS
BEGIN
    DECLARE @Days INT;
    SELECT @Days = DATEDIFF(DAY, CAST(SYSDATETIME() AS DATE), ValidTill)
    FROM dbo.Subscribers
    WHERE SubscriberID = @SubscriberID;
    RETURN CASE WHEN @Days IS NULL OR @Days < 0 THEN 0 ELSE @Days END;
END;
GO
CREATE OR ALTER FUNCTION dbo.fn_LastFiveRecharges (@SubscriberID INT)
RETURNS TABLE
AS
RETURN
(
    SELECT TOP (5) r.RechargeID, r.RechargeDate, p.PlanName, r.Amount
    FROM dbo.Recharges r
    JOIN dbo.Plans p ON p.PlanID = r.PlanID
    WHERE r.SubscriberID = @SubscriberID
    ORDER BY r.RechargeDate DESC, r.RechargeID DESC
);
GO
DECLARE @b DECIMAL(10,2);
EXEC dbo.usp_Recharge @SubscriberID = 1, @PlanID = 2, @Amount = 199, @NewBalance = @b OUTPUT;
SELECT @b AS NewBalance, dbo.fn_ValidityDaysLeft(1) AS ValidityDaysLeft;
GO
DECLARE @b DECIMAL(10,2);
BEGIN TRY
    EXEC dbo.usp_Recharge @SubscriberID = 1, @PlanID = 3, @Amount = 50, @NewBalance = @b OUTPUT;
END TRY
BEGIN CATCH
    SELECT ERROR_MESSAGE() AS ErrorMessage;
END CATCH;
GO
SELECT * FROM dbo.fn_LastFiveRecharges(1);
GO
