db = db.getSiblingDB('retail');
db.orders.drop();
db.vw_order_status_counts.drop();
db.orders.insertMany([
  { orderNumber: 'ORD-000001', customerId: 1, status: 'Pending', total: 1795, createdAt: new Date(Date.now() - 6 * 864e5) },
  { orderNumber: 'ORD-000002', customerId: 2, status: 'Pending', total: 8500, createdAt: new Date(Date.now() - 4 * 864e5) },
  { orderNumber: 'ORD-000003', customerId: 3, status: 'Pending', total: 900, createdAt: new Date(Date.now() - 864e5) },
  { orderNumber: 'ORD-000004', customerId: 1, status: 'Shipped', total: 650, createdAt: new Date(Date.now() - 8 * 864e5) },
  { orderNumber: 'ORD-000005', customerId: 2, status: 'Delivered', total: 300, createdAt: new Date(Date.now() - 10 * 864e5) }
]);
db.createView('vw_order_status_counts', 'orders', [
  { $group: { _id: '$status', orders: { $sum: 1 }, totalValue: { $sum: '$total' } } },
  { $project: { _id: 0, status: '$_id', orders: 1, totalValue: 1 } },
  { $sort: { orders: -1 } }
]);
db.vw_order_status_counts.find();
db.orders.insertOne({ orderNumber: 'ORD-000006', customerId: 3, status: 'Shipped', total: 99, createdAt: new Date() });
db.vw_order_status_counts.find();
