db = db.getSiblingDB('retail');
if (db.products.countDocuments() === 0) {
  db.products.insertMany([
    { _id: 1, name: 'Keyboard', cost: 400, price: 650 },
    { _id: 2, name: 'Mouse', cost: 150, price: 300 },
    { _id: 3, name: 'Monitor', cost: 6000, price: 8500 }
  ]);
}
db.products.updateOne({ _id: 1 }, { $set: { price: 700 } });
db.products.updateMany({ _id: { $in: [2, 3] } }, { $mul: { price: 0.9 } });
db.products.updateOne({ _id: 1 }, { $set: { name: 'Keyboard Pro' } });
