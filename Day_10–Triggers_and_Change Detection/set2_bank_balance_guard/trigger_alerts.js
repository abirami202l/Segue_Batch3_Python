db = db.getSiblingDB('bank');
db.fraud_alerts.insertOne({ accountId: 2, type: 'UnusualLocation', amount: 45000, severity: 'high', createdAt: new Date() });
db.fraud_alerts.insertMany([
  { accountId: 4, type: 'RapidWithdrawals', amount: 9000, severity: 'medium', createdAt: new Date() },
  { accountId: 1, type: 'CardNotPresent', amount: 120000, severity: 'critical', createdAt: new Date() }
]);
db.fraud_alerts.updateOne({ accountId: 4 }, { $set: { reviewed: true } });
