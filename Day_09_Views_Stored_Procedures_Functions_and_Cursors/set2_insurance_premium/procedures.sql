USE InsurancePremium;
GO
CREATE OR ALTER FUNCTION dbo.fn_PremiumWithNoClaimDiscount (@BasePremium DECIMAL(12,2), @NoClaimYears INT)
RETURNS DECIMAL(12,2)
AS
BEGIN
    DECLARE @Discount DECIMAL(4,2) = CASE WHEN @NoClaimYears >= 5 THEN 0.25 WHEN @NoClaimYears < 0 THEN 0 ELSE @NoClaimYears * 0.05 END;
    RETURN CAST(@BasePremium * (1 - @Discount) AS DECIMAL(12,2));
END;
GO
CREATE OR ALTER FUNCTION dbo.fn_RenewalQuotes (@AgentID INT)
RETURNS TABLE
AS
RETURN
(
    SELECT p.PolicyID, c.FullName, p.PolicyType, p.RenewalDate, p.CurrentPremium,
           dbo.fn_PremiumWithNoClaimDiscount(p.BasePremium, p.NoClaimYears) AS QuotedPremium,
           p.CurrentPremium - dbo.fn_PremiumWithNoClaimDiscount(p.BasePremium, p.NoClaimYears) AS Saving
    FROM dbo.Policies p
    JOIN dbo.Customers c ON c.CustomerID = p.CustomerID
    WHERE p.AgentID = @AgentID
      AND p.Status = 'Active'
      AND p.RenewalDate BETWEEN CAST(SYSDATETIME() AS DATE) AND DATEADD(DAY, 30, CAST(SYSDATETIME() AS DATE))
);
GO
CREATE OR ALTER PROCEDURE dbo.usp_RenewPolicy
    @PolicyID INT,
    @NewPremium DECIMAL(12,2) OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;
    BEGIN TRY
        BEGIN TRANSACTION;
        DECLARE @Status VARCHAR(20), @Base DECIMAL(12,2), @Old DECIMAL(12,2), @Years INT;
        SELECT @Status = Status, @Base = BasePremium, @Old = CurrentPremium, @Years = NoClaimYears
        FROM dbo.Policies WITH (UPDLOCK, HOLDLOCK)
        WHERE PolicyID = @PolicyID;
        IF @Status IS NULL THROW 50001, 'Policy not found.', 1;
        IF @Status <> 'Active' THROW 50002, 'Policy is not active.', 1;
        IF EXISTS (SELECT 1 FROM dbo.Claims WHERE PolicyID = @PolicyID AND Status = 'Pending')
            THROW 50003, 'Policy has a pending claim.', 1;
        SET @NewPremium = dbo.fn_PremiumWithNoClaimDiscount(@Base, @Years);
        UPDATE dbo.Policies
        SET CurrentPremium = @NewPremium,
            NoClaimYears = NoClaimYears + 1,
            RenewalDate = DATEADD(YEAR, 1, RenewalDate),
            PremiumDueDate = DATEADD(YEAR, 1, PremiumDueDate),
            PremiumPaid = 0
        WHERE PolicyID = @PolicyID;
        INSERT dbo.PolicyAudit (PolicyID, Action, OldPremium, NewPremium)
        VALUES (@PolicyID, 'Renewed', @Old, @NewPremium);
        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        SET @NewPremium = NULL;
        THROW;
    END CATCH
END;
GO
DECLARE @p DECIMAL(12,2);
EXEC dbo.usp_RenewPolicy @PolicyID = 1, @NewPremium = @p OUTPUT;
SELECT @p AS NewPremium;
GO
DECLARE @p DECIMAL(12,2);
BEGIN TRY
    EXEC dbo.usp_RenewPolicy @PolicyID = 2, @NewPremium = @p OUTPUT;
END TRY
BEGIN CATCH
    SELECT ERROR_MESSAGE() AS ErrorMessage;
END CATCH;
GO
SELECT * FROM dbo.fn_RenewalQuotes(1);
SELECT * FROM dbo.PolicyAudit;
GO
