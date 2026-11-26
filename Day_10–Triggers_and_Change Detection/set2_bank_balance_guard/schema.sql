IF DB_ID('BankGuard') IS NULL CREATE DATABASE BankGuard;
GO
USE BankGuard;
GO
ALTER DATABASE BankGuard SET RECURSIVE_TRIGGERS OFF;
GO
DROP VIEW IF EXISTS dbo.vw_accounts;
DROP TABLE IF EXISTS dbo.trigger_log, dbo.transaction_audit, dbo.account_transaction, dbo.accounts;
GO
CREATE TABLE dbo.accounts (
    account_id INT PRIMARY KEY,
    customer_name NVARCHAR(100) NOT NULL,
    account_type VARCHAR(10) NOT NULL CHECK (account_type IN ('Savings','Current')),
    balance DECIMAL(14,2) NOT NULL,
    modified_at DATETIME2 NULL
);
CREATE TABLE dbo.account_transaction (
    txn_id INT IDENTITY PRIMARY KEY,
    account_id INT NOT NULL REFERENCES dbo.accounts(account_id),
    txn_type VARCHAR(10) NOT NULL CHECK (txn_type IN ('Deposit','Withdrawal')),
    amount DECIMAL(14,2) NOT NULL CHECK (amount > 0),
    txn_date DATETIME2 NOT NULL DEFAULT SYSDATETIME()
);
CREATE TABLE dbo.transaction_audit (
    audit_id INT IDENTITY PRIMARY KEY,
    txn_id INT NOT NULL,
    account_id INT NOT NULL,
    action VARCHAR(10) NOT NULL,
    old_type VARCHAR(10) NULL,
    new_type VARCHAR(10) NULL,
    old_amount DECIMAL(14,2) NULL,
    new_amount DECIMAL(14,2) NULL,
    changed_by SYSNAME NOT NULL DEFAULT ORIGINAL_LOGIN(),
    changed_at DATETIME2 NOT NULL DEFAULT SYSDATETIME()
);
CREATE TABLE dbo.trigger_log (
    log_id INT IDENTITY PRIMARY KEY,
    trigger_name SYSNAME NOT NULL,
    nest_level INT NOT NULL,
    logged_at DATETIME2 NOT NULL DEFAULT SYSDATETIME()
);
GO
CREATE VIEW dbo.vw_accounts AS
SELECT account_id, customer_name, account_type, balance FROM dbo.accounts;
GO
INSERT dbo.accounts (account_id, customer_name, account_type, balance) VALUES
(1,'Anita Das','Current',1000),(2,'Karan Mehta','Savings',2000),(3,'Latha Nair','Savings',300),
(4,'Suresh Babu','Savings',900),(5,'Meena Iyer','Current',100);
GO
