USE InsurancePremium;
GO
CREATE OR ALTER PROCEDURE dbo.usp_LapsePolicies_Cursor
AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @PolicyID INT, @OldStatus VARCHAR(20);
    DECLARE c CURSOR LOCAL FAST_FORWARD FOR
        SELECT PolicyID, Status
        FROM dbo.Policies
        WHERE Status = 'Active' AND PremiumPaid = 0 AND PremiumDueDate < DATEADD(DAY, -30, CAST(SYSDATETIME() AS DATE));
    OPEN c;
    FETCH NEXT FROM c INTO @PolicyID, @OldStatus;
    WHILE @@FETCH_STATUS = 0
    BEGIN
        UPDATE dbo.Policies SET Status = 'Lapsed' WHERE PolicyID = @PolicyID;
        INSERT dbo.PolicyStatusLog (PolicyID, OldStatus, NewStatus) VALUES (@PolicyID, @OldStatus, 'Lapsed');
        FETCH NEXT FROM c INTO @PolicyID, @OldStatus;
    END;
    CLOSE c;
    DEALLOCATE c;
END;
GO
CREATE OR ALTER PROCEDURE dbo.usp_LapsePolicies_SetBased
AS
BEGIN
    SET NOCOUNT ON;
    UPDATE dbo.Policies
    SET Status = 'Lapsed'
    OUTPUT inserted.PolicyID, deleted.Status, inserted.Status INTO dbo.PolicyStatusLog (PolicyID, OldStatus, NewStatus)
    WHERE Status = 'Active' AND PremiumPaid = 0 AND PremiumDueDate < DATEADD(DAY, -30, CAST(SYSDATETIME() AS DATE));
END;
GO
DELETE FROM dbo.PolicyStatusLog;
DECLARE @t0 DATETIME2 = SYSDATETIME();
EXEC dbo.usp_LapsePolicies_Cursor;
SELECT 'Cursor' AS Method, DATEDIFF(MICROSECOND, @t0, SYSDATETIME()) AS Microseconds, COUNT(*) AS PoliciesLapsed FROM dbo.PolicyStatusLog;
UPDATE dbo.Policies SET Status = 'Active' WHERE PolicyID IN (SELECT PolicyID FROM dbo.PolicyStatusLog);
DELETE FROM dbo.PolicyStatusLog;
SET @t0 = SYSDATETIME();
EXEC dbo.usp_LapsePolicies_SetBased;
SELECT 'Set-based' AS Method, DATEDIFF(MICROSECOND, @t0, SYSDATETIME()) AS Microseconds, COUNT(*) AS PoliciesLapsed FROM dbo.PolicyStatusLog;
SELECT PolicyID, Status FROM dbo.Policies;
GO
