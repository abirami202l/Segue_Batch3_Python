db = db.getSiblingDB('bank');
if (!db.getCollectionNames().includes('fraud_alerts')) db.createCollection('fraud_alerts');
const cursor = db.fraud_alerts.watch([{ $match: { operationType: 'insert' } }]);
print('Watching fraud_alerts for inserts...');
while (!cursor.isClosed()) {
  const e = cursor.tryNext();
  if (e) {
    const a = e.fullDocument;
    print(`ALERT ${a._id}: account ${a.accountId}, ${a.type}, amount ${a.amount}, severity ${a.severity}`);
  } else {
    sleep(500);
  }
}
