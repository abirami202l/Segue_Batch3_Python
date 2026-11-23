IF DB_ID('InsurancePremium') IS NULL CREATE DATABASE InsurancePremium;
GO
USE InsurancePremium;
GO
DROP TABLE IF EXISTS dbo.PolicyStatusLog, dbo.PolicyAudit, dbo.Claims, dbo.Policies, dbo.Agents, dbo.Customers;
GO
CREATE TABLE dbo.Customers (
    CustomerID INT IDENTITY PRIMARY KEY,
    FullName NVARCHAR(100) NOT NULL,
    Email NVARCHAR(100),
    Phone VARCHAR(20),
    DateOfBirth DATE,
    NationalID VARCHAR(20),
    BankAccountNo VARCHAR(30)
);
CREATE TABLE dbo.Agents (AgentID INT IDENTITY PRIMARY KEY, AgentName NVARCHAR(100) NOT NULL);
CREATE TABLE dbo.Policies (
    PolicyID INT IDENTITY PRIMARY KEY,
    CustomerID INT NOT NULL REFERENCES dbo.Customers(CustomerID),
    AgentID INT NOT NULL REFERENCES dbo.Agents(AgentID),
    PolicyType VARCHAR(30) NOT NULL,
    Status VARCHAR(20) NOT NULL DEFAULT 'Active',
    BasePremium DECIMAL(12,2) NOT NULL,
    CurrentPremium DECIMAL(12,2) NOT NULL,
    NoClaimYears INT NOT NULL DEFAULT 0,
    RenewalDate DATE NOT NULL,
    PremiumDueDate DATE NOT NULL,
    PremiumPaid BIT NOT NULL DEFAULT 0
);
CREATE TABLE dbo.Claims (
    ClaimID INT IDENTITY PRIMARY KEY,
    PolicyID INT NOT NULL REFERENCES dbo.Policies(PolicyID),
    ClaimDate DATE NOT NULL,
    Status VARCHAR(20) NOT NULL
);
CREATE TABLE dbo.PolicyAudit (
    AuditID INT IDENTITY PRIMARY KEY,
    PolicyID INT NOT NULL,
    Action VARCHAR(30) NOT NULL,
    OldPremium DECIMAL(12,2),
    NewPremium DECIMAL(12,2),
    AuditDate DATETIME2 NOT NULL DEFAULT SYSDATETIME()
);
CREATE TABLE dbo.PolicyStatusLog (
    LogID INT IDENTITY PRIMARY KEY,
    PolicyID INT NOT NULL,
    OldStatus VARCHAR(20) NOT NULL,
    NewStatus VARCHAR(20) NOT NULL,
    LoggedAt DATETIME2 NOT NULL DEFAULT SYSDATETIME()
);
GO
INSERT dbo.Customers (FullName, Email, Phone, DateOfBirth, NationalID, BankAccountNo) VALUES
('Anita Das','anita@example.com','9000000001','1985-04-02','NID1001','ACC1001'),
('Karan Mehta','karan@example.com','9000000002','1979-09-15','NID1002','ACC1002'),
('Latha Nair','latha@example.com','9000000003','1990-01-20','NID1003','ACC1003'),
('Suresh Babu','suresh@example.com','9000000004','1972-11-11','NID1004','ACC1004');
INSERT dbo.Agents (AgentName) VALUES ('Agent One'),('Agent Two');
INSERT dbo.Policies (CustomerID, AgentID, PolicyType, Status, BasePremium, CurrentPremium, NoClaimYears, RenewalDate, PremiumDueDate, PremiumPaid) VALUES
(1,1,'Health','Active',12000,12000,3,DATEADD(DAY,10,CAST(SYSDATETIME() AS DATE)),DATEADD(DAY,10,CAST(SYSDATETIME() AS DATE)),0),
(2,1,'Motor','Active',8000,8000,1,DATEADD(DAY,25,CAST(SYSDATETIME() AS DATE)),DATEADD(DAY,25,CAST(SYSDATETIME() AS DATE)),0),
(3,2,'Life','Active',20000,20000,6,DATEADD(DAY,60,CAST(SYSDATETIME() AS DATE)),DATEADD(DAY,-40,CAST(SYSDATETIME() AS DATE)),0),
(4,2,'Motor','Active',9000,9000,0,DATEADD(DAY,5,CAST(SYSDATETIME() AS DATE)),DATEADD(DAY,-35,CAST(SYSDATETIME() AS DATE)),0),
(1,2,'Motor','Expired',7000,7000,0,DATEADD(DAY,-100,CAST(SYSDATETIME() AS DATE)),DATEADD(DAY,-100,CAST(SYSDATETIME() AS DATE)),1);
INSERT dbo.Claims (PolicyID, ClaimDate, Status) VALUES (2,DATEADD(DAY,-20,CAST(SYSDATETIME() AS DATE)),'Pending'),(3,DATEADD(DAY,-400,CAST(SYSDATETIME() AS DATE)),'Settled');
GO
