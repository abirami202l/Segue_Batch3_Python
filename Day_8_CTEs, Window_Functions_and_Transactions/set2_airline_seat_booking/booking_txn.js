
const air = db.getSiblingDB("airline");
air.seats.drop(); air.bookings.drop();
air.seats.insertMany([
  { _id: "AI101-12A", flightNo: "AI101", seatNo: "12A", status: "AVAILABLE" },
  { _id: "AI101-12B", flightNo: "AI101", seatNo: "12B", status: "AVAILABLE" }
]);
air.bookings.createIndex({ flightNo: 1, seatNo: 1 }, { unique: true });   

function bookSeat(flightNo, seatNo, passengerId, fare) {
  const session = db.getMongo().startSession();
  const seats    = session.getDatabase("airline").seats;
  const bookings = session.getDatabase("airline").bookings;
  try {
    session.withTransaction(() => {
      // Conditional update = atomic check-and-set on the seat document
      const r = seats.updateOne(
        { _id: `${flightNo}-${seatNo}`, status: "AVAILABLE" },
        { $set: { status: "BOOKED", bookedBy: passengerId } },
        { session });
      if (r.matchedCount === 0) throw new Error("Seat is not available");

      bookings.insertOne({ flightNo, seatNo, passengerId, fare, bookedAt: new Date() }, { session });
    }, { readConcern: { level: "snapshot" }, writeConcern: { w: "majority" } });
    print(`BOOKED ${flightNo} ${seatNo} for passenger ${passengerId}`);
  } catch (e) {
    print(`FAILED ${flightNo} ${seatNo} for passenger ${passengerId}: ${e.message}`);
  } finally {
    session.endSession();
  }
}

bookSeat("AI101", "12A", 1, 6500);   
bookSeat("AI101", "12A", 2, 6500);    
printjson(air.seats.find().toArray());
printjson(air.bookings.find().toArray());


