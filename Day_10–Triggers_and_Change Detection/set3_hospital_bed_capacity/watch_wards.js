db = db.getSiblingDB('hospital');
if (!db.getCollectionNames().includes('ward_alerts')) db.createCollection('ward_alerts');
const pipeline = [{ $match: { operationType: 'insert', 'fullDocument.severity': 'critical' } }];
const cursor = db.ward_alerts.watch(pipeline);
print('Watching ward_alerts for critical alerts...');
while (!cursor.isClosed()) {
  const e = cursor.tryNext();
  if (e) {
    const a = e.fullDocument;
    print(`CRITICAL: ward ${a.ward} at ${a.createdAt.toISOString()} (${a.message})`);
  } else {
    sleep(500);
  }
}
