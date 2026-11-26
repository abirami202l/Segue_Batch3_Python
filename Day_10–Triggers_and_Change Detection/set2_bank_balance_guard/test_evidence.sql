USE BankGuard;
GO
INSERT dbo.account_transaction (account_id, txn_type, amount) VALUES (1,'Deposit',500),(2,'Withdrawal',200),(3,'Deposit',50);
UPDATE dbo.account_transaction SET amount = 250 WHERE account_id = 2;
DELETE FROM dbo.account_transaction WHERE account_id = 3;
SELECT * FROM dbo.account_transaction;
SELECT * FROM dbo.transaction_audit ORDER BY audit_id;
GO
BEGIN TRY
    DELETE FROM dbo.transaction_audit;
END TRY
BEGIN CATCH
    SELECT ERROR_NUMBER() AS ErrorNumber, ERROR_MESSAGE() AS ErrorMessage;
END CATCH;
GO
SELECT * FROM dbo.vw_accounts ORDER BY account_id;
GO
BEGIN TRY
    BEGIN TRANSACTION;
    UPDATE dbo.vw_accounts SET balance = balance - 500 WHERE account_id BETWEEN 1 AND 5;
    COMMIT TRANSACTION;
END TRY
BEGIN CATCH
    SELECT ERROR_NUMBER() AS ErrorNumber, ERROR_MESSAGE() AS ErrorMessage;
    IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
END CATCH;
GO
SELECT * FROM dbo.vw_accounts ORDER BY account_id;
GO
UPDATE dbo.vw_accounts SET balance = balance - 500 WHERE account_id IN (1, 2, 4, 5);
SELECT * FROM dbo.vw_accounts ORDER BY account_id;
GO
ALTER DATABASE BankGuard SET RECURSIVE_TRIGGERS ON;
GO
CREATE OR ALTER TRIGGER dbo.trg_accounts_touch
ON dbo.accounts
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    INSERT dbo.trigger_log (trigger_name, nest_level) VALUES ('trg_accounts_touch', TRIGGER_NESTLEVEL());
    UPDATE a SET modified_at = SYSDATETIME() FROM dbo.accounts a JOIN inserted i ON i.account_id = a.account_id;
END;
GO
BEGIN TRY
    UPDATE dbo.accounts SET balance = balance + 1 WHERE account_id = 1;
END TRY
BEGIN CATCH
    SELECT ERROR_NUMBER() AS ErrorNumber, ERROR_MESSAGE() AS ErrorMessage;
END CATCH;
SELECT COUNT(*) AS LogRowsAfterFailure FROM dbo.trigger_log;
GO
CREATE OR ALTER TRIGGER dbo.trg_accounts_touch
ON dbo.accounts
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    IF TRIGGER_NESTLEVEL(OBJECT_ID('dbo.trg_accounts_touch'), 'AFTER', 'DML') > 1 RETURN;
    INSERT dbo.trigger_log (trigger_name, nest_level) VALUES ('trg_accounts_touch', TRIGGER_NESTLEVEL());
    UPDATE a SET modified_at = SYSDATETIME() FROM dbo.accounts a JOIN inserted i ON i.account_id = a.account_id;
END;
GO
UPDATE dbo.accounts SET balance = balance + 1 WHERE account_id = 1;
SELECT * FROM dbo.trigger_log;
SELECT account_id, balance, modified_at FROM dbo.accounts WHERE account_id = 1;
GO
DROP TRIGGER dbo.trg_accounts_touch;
ALTER DATABASE BankGuard SET RECURSIVE_TRIGGERS OFF;
GO
