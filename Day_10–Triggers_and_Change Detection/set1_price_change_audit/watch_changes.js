db = db.getSiblingDB('retail');
if (!db.getCollectionNames().includes('products')) db.createCollection('products');
db.runCommand({ collMod: 'products', changeStreamPreAndPostImages: { enabled: true } });
const pipeline = [
  { $match: { operationType: 'update', 'updateDescription.updatedFields.price': { $exists: true } } }
];
const cursor = db.products.watch(pipeline, { fullDocument: 'updateLookup', fullDocumentBeforeChange: 'whenAvailable' });
print('Watching products for price changes...');
while (!cursor.isClosed()) {
  const e = cursor.tryNext();
  if (e) {
    const before = e.fullDocumentBeforeChange ? e.fullDocumentBeforeChange.price : null;
    print(`${e.fullDocument.name} (${e.documentKey._id}): ${before} -> ${e.fullDocument.price} at ${e.wallTime}`);
  } else {
    sleep(500);
  }
}
