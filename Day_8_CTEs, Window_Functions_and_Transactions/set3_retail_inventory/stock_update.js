

const retail = db.getSiblingDB("retail");
retail.products.drop(); retail.orders.drop();
retail.products.insertMany([
  { _id: "P1", name: "Laptop",  category: "Electronics", stock: 15, price: 55000 },
  { _id: "P4", name: "Tablet",  category: "Electronics", stock: 5,  price: 25000 }
]);


function reserve(productId, qty) {
  const r = retail.products.updateOne(
    { _id: productId, stock: { $gte: qty } },     
    { $inc: { stock: -qty } });
  if (r.modifiedCount === 1) print(`Reserved ${qty} of ${productId}`);
  else print(`REJECTED: insufficient stock for ${productId} (requested ${qty})`);
}

function release(productId, qty) { retail.products.updateOne({ _id: productId }, { $inc: { stock: qty } }); }

reserve("P1", 2);    
reserve("P4", 6);    
release("P1", 2);    
printjson(retail.products.find().toArray());


function placeOrder(orderId, lines) {
  const session = db.getMongo().startSession();
  const p = session.getDatabase("retail").products, o = session.getDatabase("retail").orders;
  try {
    session.withTransaction(() => {
      for (const l of lines) {
        const r = p.updateOne({ _id: l.productId, stock: { $gte: l.qty } }, { $inc: { stock: -l.qty } }, { session });
        if (r.modifiedCount === 0) throw new Error("Insufficient stock for " + l.productId);
      }
      o.insertOne({ _id: orderId, status: "PLACED", lines, at: new Date() }, { session });
    });
    print("Order placed: " + orderId);
  } catch (e) { print("Order rolled back: " + e.message); }
  finally { session.endSession(); }
}
placeOrder("O-1", [{ productId: "P1", qty: 1 }, { productId: "P4", qty: 2 }]);   
placeOrder("O-2", [{ productId: "P1", qty: 1 }, { productId: "P4", qty: 9 }]);   
printjson(retail.products.find().toArray());
