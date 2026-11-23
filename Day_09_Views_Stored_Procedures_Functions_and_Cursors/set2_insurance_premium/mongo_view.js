db = db.getSiblingDB('insurance');
db.customer_communications.drop();
db.vw_unresolved_complaints.drop();
db.customer_communications.insertMany([
  { customerId: 1, policyId: 1, type: 'Complaint', channel: 'Email', subject: 'Premium increase', resolved: false, createdAt: new Date() },
  { customerId: 2, policyId: 2, type: 'Complaint', channel: 'Phone', subject: 'Claim delay', resolved: true, createdAt: new Date() },
  { customerId: 3, policyId: 3, type: 'Enquiry', channel: 'Email', subject: 'Renewal date', resolved: false, createdAt: new Date() },
  { customerId: 4, policyId: 4, type: 'Complaint', channel: 'Chat', subject: 'Wrong address', resolved: false, createdAt: new Date() }
]);
db.createView('vw_unresolved_complaints', 'customer_communications', [
  { $match: { type: 'Complaint', resolved: false } },
  { $project: { _id: 0, customerId: 1, policyId: 1, channel: 1, subject: 1, createdAt: 1 } },
  { $sort: { createdAt: -1 } }
]);
db.vw_unresolved_complaints.find();
