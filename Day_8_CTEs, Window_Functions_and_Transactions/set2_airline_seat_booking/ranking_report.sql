USE AirlineDB;
GO
DELETE FROM dbo.Bookings;
INSERT dbo.Bookings (FlightId, SeatNo, PassengerId, Fare, BookedAt) VALUES
 (101,'12A',1,9000,'2026-10-01'), (101,'12B',2,9000,'2026-10-02'),   
 (101,'12C',3,7500,'2026-10-03'), (101,'14A',4,6000,'2026-10-04'),
 (101,'14B',5,6000,'2026-10-05'), (101,'14C',6,4500,'2026-10-06'),   
 (102,'5A', 1,12000,'2026-10-02'),(102,'5B', 3,8000,'2026-10-03'),
 (102,'6A', 5,8000,'2026-10-04'), (102,'6B', 2,5000,'2026-10-05');   
GO

SELECT f.FlightNo, p.PassengerName, b.Fare,
       RANK()       OVER (PARTITION BY b.FlightId ORDER BY b.Fare DESC) AS FareRank,
       DENSE_RANK() OVER (PARTITION BY b.FlightId ORDER BY b.Fare DESC) AS FareDenseRank
FROM dbo.Bookings b
JOIN dbo.Flights f    ON f.FlightId = b.FlightId
JOIN dbo.Passengers p ON p.PassengerId = b.PassengerId
ORDER BY f.FlightNo, b.Fare DESC, p.PassengerName;

GO

WITH Ranked AS (
    SELECT b.BookingId, b.FlightId, f.FlightNo, p.PassengerName, b.Fare,
           RANK()       OVER (PARTITION BY b.FlightId ORDER BY b.Fare DESC) AS FareRank,
           DENSE_RANK() OVER (PARTITION BY b.FlightId ORDER BY b.Fare DESC) AS FareDenseRank
    FROM dbo.Bookings b
    JOIN dbo.Flights f    ON f.FlightId = b.FlightId
    JOIN dbo.Passengers p ON p.PassengerId = b.PassengerId
)
SELECT FlightNo, PassengerName, Fare, FareRank, FareDenseRank,
       SUM(Fare) OVER (PARTITION BY FlightId
                       ORDER BY Fare DESC, BookingId         
                       ROWS UNBOUNDED PRECEDING) AS RunningRevenue,
       SUM(Fare) OVER (PARTITION BY FlightId)                  AS FlightTotal
FROM Ranked
ORDER BY FlightNo, Fare DESC, BookingId;
