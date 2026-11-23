```

const bank = db.getSiblingDB("bankdb");

bank.accounts.drop();
bank.transactions.drop();

bank.accounts.insertMany([
  { _id: 1, holder: "Asha", balance: 10000, status: "ACTIVE" },
  { _id: 2, holder: "Ravi", balance: 5000, status: "ACTIVE" },
  { _id: 4, holder: "Karthik", balance: 2000, status: "FROZEN" }
]);

function transfer(from, to, amount, failAfterDebit = false) {
  const session = db.getMongo().startSession();

  try {
    session.withTransaction(() => {
      const accounts = session.getDatabase("bankdb").accounts;
      const txns = session.getDatabase("bankdb").transactions;

      if (amount <= 0) throw new Error("Invalid transfer amount");

      const src = accounts.findOne({ _id: from });
      const dst = accounts.findOne({ _id: to });

      if (!src || !dst) throw new Error("Account not found");

      if (src.status !== "ACTIVE" || dst.status !== "ACTIVE")
        throw new Error("Account not ACTIVE");

      if (src.balance < amount)
        throw new Error("Insufficient balance");

      const debit = accounts.updateOne(
        { _id: from, status: "ACTIVE", balance: { $gte: amount } },
        { $inc: { balance: -amount } }
      );

      if (debit.modifiedCount !== 1)
        throw new Error("Debit failed");

      txns.insertOne({
        accountId: from,
        type: "DEBIT",
        amount: amount,
        at: new Date()
      });

      if (failAfterDebit)
        throw new Error("Simulated failure after debit");

      const credit = accounts.updateOne(
        { _id: to, status: "ACTIVE" },
        { $inc: { balance: amount } }
      );

      if (credit.modifiedCount !== 1)
        throw new Error("Credit failed");

      txns.insertOne({
        accountId: to,
        type: "CREDIT",
        amount: amount,
        at: new Date()
      });

    }, {
      readConcern: { level: "snapshot" },
      writeConcern: { w: "majority" }
    });

    print(`SUCCESS: Transferred ${amount} from ${from} to ${to}`);

  } catch (e) {
    print("ROLLED BACK: " + e.message);

  } finally {
    session.endSession();
  }
}

print("--- BEFORE TRANSFER ---");
printjson(bank.accounts.find().toArray());

transfer(1, 2, 500);
transfer(1, 2, 700, true);
transfer(4, 1, 100);

print("--- AFTER TRANSFER ---");
printjson(bank.accounts.find().toArray());

print("--- TRANSACTION RECORDS ---");
printjson(bank.transactions.find().toArray());

print("Total transaction records: " +
      bank.transactions.countDocuments());

```