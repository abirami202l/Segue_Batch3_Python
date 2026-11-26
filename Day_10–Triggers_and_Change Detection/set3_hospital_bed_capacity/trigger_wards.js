db = db.getSiblingDB('hospital');
db.ward_alerts.insertOne({ ward: 'General', severity: 'info', message: 'Linen restock', createdAt: new Date() });
db.ward_alerts.insertOne({ ward: 'ICU', severity: 'critical', message: 'ICU at full capacity', createdAt: new Date() });
db.ward_alerts.insertOne({ ward: 'ICU', severity: 'warning', message: 'Ventilator low', createdAt: new Date() });
db.ward_alerts.insertOne({ ward: 'Emergency', severity: 'critical', message: 'No free beds', createdAt: new Date() });
