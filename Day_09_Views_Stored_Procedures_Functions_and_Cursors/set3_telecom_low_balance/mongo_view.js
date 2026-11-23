db = db.getSiblingDB('telecom');
db.notification_log.drop();
db.vw_unread_per_subscriber.drop();
db.notification_log.insertMany([
  { subscriberId: 1, message: 'Low balance: 20', read: false, createdAt: new Date() },
  { subscriberId: 1, message: 'Plan expiring', read: false, createdAt: new Date() },
  { subscriberId: 1, message: 'Welcome', read: true, createdAt: new Date() },
  { subscriberId: 2, message: 'Low balance: 45', read: false, createdAt: new Date() },
  { subscriberId: 4, message: 'Low balance: 45', read: true, createdAt: new Date() }
]);
db.createView('vw_unread_per_subscriber', 'notification_log', [
  { $match: { read: false } },
  { $group: { _id: '$subscriberId', unreadCount: { $sum: 1 }, lastUnreadAt: { $max: '$createdAt' } } },
  { $project: { _id: 0, subscriberId: '$_id', unreadCount: 1, lastUnreadAt: 1 } },
  { $sort: { unreadCount: -1 } }
]);
db.vw_unread_per_subscriber.find();
