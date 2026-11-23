USE TelecomPrepaid;
GO
CREATE OR ALTER VIEW dbo.vw_prepaid_subscribers AS
SELECT s.SubscriberID, s.MobileNo, s.FullName, s.PlanID, s.Balance, s.ValidTill
FROM dbo.Subscribers s
WHERE s.SubscriberType = 'Prepaid';
GO
CREATE OR ALTER VIEW dbo.vw_recharge_summary AS
SELECT v.SubscriberID, v.MobileNo, v.FullName,
       COUNT(r.RechargeID) AS RechargeCount,
       ISNULL(SUM(r.Amount), 0) AS TotalRecharged,
       MAX(r.RechargeDate) AS LastRechargeDate
FROM dbo.vw_prepaid_subscribers v
LEFT JOIN dbo.Recharges r ON r.SubscriberID = v.SubscriberID
GROUP BY v.SubscriberID, v.MobileNo, v.FullName;
GO
IF DATABASE_PRINCIPAL_ID('role_support') IS NULL CREATE ROLE role_support;
GRANT SELECT ON dbo.vw_prepaid_subscribers TO role_support;
GRANT SELECT ON dbo.vw_recharge_summary TO role_support;
DENY SELECT ON dbo.Subscribers TO role_support;
GO
SELECT * FROM dbo.vw_prepaid_subscribers WHERE SubscriberID <= 4;
SELECT * FROM dbo.vw_recharge_summary WHERE SubscriberID <= 4;
SELECT COUNT(*) AS PostpaidVisibleInView FROM dbo.vw_prepaid_subscribers WHERE SubscriberID = 3;
GO
