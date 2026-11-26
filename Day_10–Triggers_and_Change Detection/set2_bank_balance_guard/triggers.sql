USE BankGuard;
GO
CREATE OR ALTER TRIGGER dbo.trg_account_transaction_audit
ON dbo.account_transaction
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;
    INSERT dbo.transaction_audit (txn_id, account_id, action, old_type, new_type, old_amount, new_amount)
    SELECT COALESCE(i.txn_id, d.txn_id),
           COALESCE(i.account_id, d.account_id),
           CASE WHEN i.txn_id IS NOT NULL AND d.txn_id IS NOT NULL THEN 'UPDATE'
                WHEN i.txn_id IS NOT NULL THEN 'INSERT'
                ELSE 'DELETE' END,
           d.txn_type, i.txn_type, d.amount, i.amount
    FROM inserted i
    FULL OUTER JOIN deleted d ON d.txn_id = i.txn_id;
END;
GO
CREATE OR ALTER TRIGGER dbo.trg_transaction_audit_immutable
ON dbo.transaction_audit
INSTEAD OF UPDATE, DELETE
AS
BEGIN
    THROW 50002, 'transaction_audit is append-only.', 1;
END;
GO
CREATE OR ALTER TRIGGER dbo.trg_vw_accounts_update
ON dbo.vw_accounts
INSTEAD OF UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    IF EXISTS (SELECT 1 FROM inserted WHERE account_type = 'Savings' AND balance < 0)
    BEGIN
        DECLARE @ids NVARCHAR(200) = (
            SELECT STRING_AGG(CAST(account_id AS VARCHAR(10)), ', ')
            FROM inserted WHERE account_type = 'Savings' AND balance < 0);
        DECLARE @msg NVARCHAR(400) = CONCAT('Savings balance cannot be negative. Account(s): ', @ids);
        THROW 50001, @msg, 1;
    END;
    UPDATE a
    SET a.customer_name = i.customer_name,
        a.account_type = i.account_type,
        a.balance = i.balance
    FROM dbo.accounts a
    JOIN inserted i ON i.account_id = a.account_id;
END;
GO
