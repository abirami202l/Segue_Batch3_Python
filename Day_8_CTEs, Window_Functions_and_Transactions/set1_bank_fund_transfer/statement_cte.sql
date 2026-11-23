
USE BankDB;
GO

DELETE FROM dbo.Transactions WHERE AccountId = 5;
DELETE FROM dbo.Accounts     WHERE AccountId = 5;
INSERT dbo.Accounts VALUES (5,'Divya',5475,'ACTIVE');  
INSERT dbo.Transactions (AccountId, TxnType, Amount, TxnDate, Description) VALUES
 (5,'CREDIT',5000,'2026-09-28','Opening deposit'),
 (5,'DEBIT',1200,'2026-10-03','Rent'),
 (5,'CREDIT',2500,'2026-10-10','Salary'),
 (5,'DEBIT', 800,'2026-10-18','Groceries'),
 (5,'FEE',    25,'2026-10-18','SMS charges');
GO

DECLARE @AccountId INT  = 5,
        @MonthStart DATE = '2026-10-01',
        @MonthEnd   DATE = '2026-11-01';

WITH Signed AS (                       
    SELECT TxnId, AccountId, TxnDate, TxnType, Description,
           CASE WHEN TxnType = 'CREDIT' THEN Amount ELSE -Amount END AS SignedAmount
    FROM dbo.Transactions
    WHERE AccountId = @AccountId
),
Running AS (                           
    SELECT *,
           ROW_NUMBER() OVER (ORDER BY TxnDate, TxnId) AS SeqNo,
           SUM(SignedAmount) OVER (ORDER BY TxnDate, TxnId
                                   ROWS UNBOUNDED PRECEDING) AS BalanceAfter
    FROM Signed
),
WithPrev AS (                         
    SELECT *,
           LAG(BalanceAfter, 1, 0) OVER (ORDER BY TxnDate, TxnId) AS PreviousBalance
    FROM Running
)
SELECT SeqNo,
       CONVERT(date, TxnDate) AS TxnDate,
       TxnType, Description, SignedAmount,
       PreviousBalance, BalanceAfter
FROM WithPrev
WHERE TxnDate >= @MonthStart AND TxnDate < @MonthEnd   
ORDER BY SeqNo;
