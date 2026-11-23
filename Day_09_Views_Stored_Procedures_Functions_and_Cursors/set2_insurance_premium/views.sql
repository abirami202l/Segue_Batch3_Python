USE InsurancePremium;
GO
CREATE OR ALTER VIEW dbo.vw_policy_due AS
SELECT p.PolicyID, p.PolicyType, p.Status, p.CurrentPremium, p.RenewalDate,
       DATEDIFF(DAY, CAST(SYSDATETIME() AS DATE), p.RenewalDate) AS DaysToRenewal,
       c.CustomerID, c.FullName, c.Email, c.Phone, p.AgentID
FROM dbo.Policies p
JOIN dbo.Customers c ON c.CustomerID = p.CustomerID
WHERE p.Status = 'Active'
  AND p.RenewalDate BETWEEN CAST(SYSDATETIME() AS DATE) AND DATEADD(DAY, 30, CAST(SYSDATETIME() AS DATE));
GO
SELECT * FROM dbo.vw_policy_due ORDER BY RenewalDate;
GO
