
IF DB_ID('BankDB') IS NULL CREATE DATABASE BankDB;
GO
USE BankDB;
GO
DROP TABLE IF EXISTS dbo.Transactions;
DROP TABLE IF EXISTS dbo.Accounts;
GO
CREATE TABLE dbo.Accounts (
    AccountId  INT PRIMARY KEY,
    HolderName NVARCHAR(50) NOT NULL,
    Balance    DECIMAL(12,2) NOT NULL CHECK (Balance >= 0),
    Status     VARCHAR(10) NOT NULL CHECK (Status IN ('ACTIVE','FROZEN','CLOSED'))
);
CREATE TABLE dbo.Transactions (
    TxnId       INT IDENTITY PRIMARY KEY,
    AccountId   INT NOT NULL REFERENCES dbo.Accounts(AccountId),
    TxnType     VARCHAR(10) NOT NULL CHECK (TxnType IN ('DEBIT','CREDIT','FEE')),
    Amount      DECIMAL(12,2) NOT NULL,
    TxnDate     DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
    Description NVARCHAR(100) NULL
);
INSERT dbo.Accounts VALUES
 (1,'Asha',   10000,'ACTIVE'),
 (2,'Ravi',    5000,'ACTIVE'),
 (3,'Meena',   1000,'ACTIVE'),
 (4,'Karthik', 2000,'FROZEN');
GO


CREATE OR ALTER PROCEDURE dbo.usp_Transfer
    @FromAccount    INT,
    @ToAccount      INT,
    @Amount         DECIMAL(12,2),
    @Fee            DECIMAL(12,2) = 0,
    @FailAfterDebit BIT = 0        
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;
    DECLARE @FromBal DECIMAL(12,2), @FromStatus VARCHAR(10), @ToStatus VARCHAR(10);

    BEGIN TRY
        BEGIN TRAN;

        SELECT @FromBal = Balance, @FromStatus = Status
        FROM dbo.Accounts WITH (UPDLOCK, ROWLOCK) WHERE AccountId = @FromAccount;
        SELECT @ToStatus = Status
        FROM dbo.Accounts WITH (UPDLOCK, ROWLOCK) WHERE AccountId = @ToAccount;

        IF @Amount <= 0                      THROW 50000, 'Amount must be positive.', 1;
        IF @FromBal IS NULL                  THROW 50001, 'Source account not found.', 1;
        IF @ToStatus IS NULL                 THROW 50001, 'Destination account not found.', 1;
        IF @FromStatus <> 'ACTIVE'           THROW 50002, 'Source account is not ACTIVE.', 1;
        IF @ToStatus   <> 'ACTIVE'           THROW 50002, 'Destination account is not ACTIVE.', 1;
        IF @FromBal < @Amount                THROW 50003, 'Insufficient balance.', 1;

      
        UPDATE dbo.Accounts SET Balance = Balance - @Amount WHERE AccountId = @FromAccount;
        INSERT dbo.Transactions (AccountId, TxnType, Amount, Description)
        VALUES (@FromAccount, 'DEBIT', @Amount, CONCAT('Transfer to ', @ToAccount));

        IF @FailAfterDebit = 1 THROW 50099, 'Simulated failure after debit.', 1;

        
        UPDATE dbo.Accounts SET Balance = Balance + @Amount WHERE AccountId = @ToAccount;
        INSERT dbo.Transactions (AccountId, TxnType, Amount, Description)
        VALUES (@ToAccount, 'CREDIT', @Amount, CONCAT('Transfer from ', @FromAccount));

     
        IF @Fee > 0
        BEGIN
            SAVE TRANSACTION FeePost;
            UPDATE dbo.Accounts SET Balance = Balance - @Fee WHERE AccountId = @FromAccount;
            INSERT dbo.Transactions (AccountId, TxnType, Amount, Description)
            VALUES (@FromAccount, 'FEE', @Fee, 'Transfer fee');

            IF (SELECT Balance FROM dbo.Accounts WHERE AccountId = @FromAccount) < 100
            BEGIN
                ROLLBACK TRANSACTION FeePost;  
                PRINT 'Fee waived: minimum balance rule. Fee step rolled back to savepoint.';
            END
        END

        COMMIT TRAN;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRAN;
        THROW;   
    END CATCH
END
GO


PRINT '== Initial balances ==';
SELECT AccountId, HolderName, Balance, Status FROM dbo.Accounts;

PRINT '== Demo A: successful transfer 1 -> 2 of 500 ==';
EXEC dbo.usp_Transfer @FromAccount=1, @ToAccount=2, @Amount=500;
SELECT AccountId, Balance FROM dbo.Accounts;

PRINT '== Demo B (Task 2): failure AFTER debit -> rollback evidence ==';
SELECT 'BEFORE' AS Stage, AccountId, Balance FROM dbo.Accounts WHERE AccountId IN (1,2);
DECLARE @TxnCountBefore INT = (SELECT COUNT(*) FROM dbo.Transactions);
BEGIN TRY
    EXEC dbo.usp_Transfer @FromAccount=1, @ToAccount=2, @Amount=700, @FailAfterDebit=1;
END TRY
BEGIN CATCH
    SELECT ERROR_NUMBER() AS ErrNo, ERROR_MESSAGE() AS ErrMsg;
END CATCH
SELECT 'AFTER' AS Stage, AccountId, Balance FROM dbo.Accounts WHERE AccountId IN (1,2);  
SELECT @TxnCountBefore AS TxnRowsBefore, COUNT(*) AS TxnRowsAfter FROM dbo.Transactions;  
SELECT @@TRANCOUNT AS OpenTransactions;                                                   

PRINT '== Demo C: validation failures (nothing is debited) ==';
BEGIN TRY EXEC dbo.usp_Transfer 3, 1, 5000;  END TRY BEGIN CATCH SELECT ERROR_MESSAGE() AS Insufficient; END CATCH
BEGIN TRY EXEC dbo.usp_Transfer 4, 1, 100;   END TRY BEGIN CATCH SELECT ERROR_MESSAGE() AS FrozenSource; END CATCH

PRINT '== Demo D (Task 3): savepoint. Fee posts normally for account 1 ==';
EXEC dbo.usp_Transfer @FromAccount=1, @ToAccount=2, @Amount=100, @Fee=10;
SELECT TxnType, Amount FROM dbo.Transactions WHERE AccountId=1 ORDER BY TxnId;

PRINT '== Demo E: account 3 (1000) sends 950 with fee 20 -> remaining 30 < 100 -> fee rolled back, transfer kept ==';
EXEC dbo.usp_Transfer @FromAccount=3, @ToAccount=2, @Amount=950, @Fee=20;
SELECT AccountId, Balance FROM dbo.Accounts WHERE AccountId IN (2,3);        
SELECT TxnType, Amount FROM dbo.Transactions WHERE AccountId=3 ORDER BY TxnId; 
GO


