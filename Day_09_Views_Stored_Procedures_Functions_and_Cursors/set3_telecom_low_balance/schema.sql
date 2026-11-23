IF DB_ID('TelecomPrepaid') IS NULL CREATE DATABASE TelecomPrepaid;
GO
USE TelecomPrepaid;
GO
DROP TABLE IF EXISTS dbo.Notifications, dbo.Recharges, dbo.Subscribers, dbo.Plans;
GO
CREATE TABLE dbo.Plans (
    PlanID INT IDENTITY PRIMARY KEY,
    PlanName NVARCHAR(50) NOT NULL,
    Price DECIMAL(10,2) NOT NULL,
    ValidityDays INT NOT NULL
);
CREATE TABLE dbo.Subscribers (
    SubscriberID INT IDENTITY PRIMARY KEY,
    MobileNo VARCHAR(15) NOT NULL,
    FullName NVARCHAR(100) NOT NULL,
    SubscriberType VARCHAR(10) NOT NULL CHECK (SubscriberType IN ('Prepaid','Postpaid')),
    PlanID INT NULL REFERENCES dbo.Plans(PlanID),
    Balance DECIMAL(10,2) NOT NULL DEFAULT 0,
    ValidTill DATE NULL
);
CREATE TABLE dbo.Recharges (
    RechargeID INT IDENTITY PRIMARY KEY,
    SubscriberID INT NOT NULL REFERENCES dbo.Subscribers(SubscriberID),
    PlanID INT NOT NULL REFERENCES dbo.Plans(PlanID),
    Amount DECIMAL(10,2) NOT NULL,
    RechargeDate DATETIME2 NOT NULL DEFAULT SYSDATETIME()
);
CREATE TABLE dbo.Notifications (
    NotificationID INT IDENTITY PRIMARY KEY,
    SubscriberID INT NOT NULL,
    Message NVARCHAR(200) NOT NULL,
    CreatedAt DATETIME2 NOT NULL DEFAULT SYSDATETIME()
);
GO
INSERT dbo.Plans (PlanName, Price, ValidityDays) VALUES ('Basic',99,28),('Standard',199,56),('Premium',299,84);
INSERT dbo.Subscribers (MobileNo, FullName, SubscriberType, PlanID, Balance, ValidTill) VALUES
('9100000001','Divya S','Prepaid',1,20,DATEADD(DAY,10,CAST(SYSDATETIME() AS DATE))),
('9100000002','Mohan K','Prepaid',2,150,DATEADD(DAY,30,CAST(SYSDATETIME() AS DATE))),
('9100000003','Priya R','Postpaid',NULL,0,NULL),
('9100000004','Vikram T','Prepaid',1,45,DATEADD(DAY,3,CAST(SYSDATETIME() AS DATE)));
INSERT dbo.Recharges (SubscriberID, PlanID, Amount, RechargeDate) VALUES
(1,1,99,DATEADD(DAY,-60,SYSDATETIME())),(1,1,99,DATEADD(DAY,-32,SYSDATETIME())),(1,2,199,DATEADD(DAY,-20,SYSDATETIME())),
(1,1,99,DATEADD(DAY,-12,SYSDATETIME())),(1,3,299,DATEADD(DAY,-8,SYSDATETIME())),(1,1,99,DATEADD(DAY,-2,SYSDATETIME())),
(2,2,199,DATEADD(DAY,-5,SYSDATETIME())),(4,1,99,DATEADD(DAY,-25,SYSDATETIME()));
GO
INSERT dbo.Subscribers (MobileNo, FullName, SubscriberType, PlanID, Balance, ValidTill)
SELECT TOP (20000)
       CONCAT('8', RIGHT('000000000' + CAST(ROW_NUMBER() OVER (ORDER BY (SELECT NULL)) AS VARCHAR(10)), 9)),
       CONCAT('Bulk Subscriber ', ROW_NUMBER() OVER (ORDER BY (SELECT NULL))),
       'Prepaid', 1,
       CAST(ABS(CHECKSUM(NEWID())) % 200 AS DECIMAL(10,2)),
       DATEADD(DAY, ABS(CHECKSUM(NEWID())) % 60, CAST(SYSDATETIME() AS DATE))
FROM sys.all_objects a CROSS JOIN sys.all_objects b;
GO
