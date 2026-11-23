
IF DB_ID('AirlineDB') IS NULL CREATE DATABASE AirlineDB;
GO
USE AirlineDB;
GO
DROP TABLE IF EXISTS dbo.Bookings; DROP TABLE IF EXISTS dbo.Seats;
DROP TABLE IF EXISTS dbo.Passengers; DROP TABLE IF EXISTS dbo.Flights;
GO
CREATE TABLE dbo.Flights    (FlightId INT PRIMARY KEY, FlightNo VARCHAR(10) NOT NULL);
CREATE TABLE dbo.Passengers (PassengerId INT PRIMARY KEY, PassengerName NVARCHAR(50) NOT NULL);
CREATE TABLE dbo.Seats (
    FlightId INT NOT NULL REFERENCES dbo.Flights, SeatNo VARCHAR(4) NOT NULL,
    Status VARCHAR(10) NOT NULL DEFAULT 'AVAILABLE' CHECK (Status IN ('AVAILABLE','BOOKED')),
    PRIMARY KEY (FlightId, SeatNo));
CREATE TABLE dbo.Bookings (
    BookingId INT IDENTITY PRIMARY KEY, FlightId INT NOT NULL, SeatNo VARCHAR(4) NOT NULL,
    PassengerId INT NOT NULL REFERENCES dbo.Passengers, Fare DECIMAL(10,2) NOT NULL,
    BookedAt DATETIME2 NOT NULL DEFAULT SYSDATETIME());
INSERT dbo.Flights VALUES (101,'AI101'),(102,'AI202');
INSERT dbo.Passengers VALUES (1,'Asha'),(2,'Ravi'),(3,'Meena'),(4,'Karthik'),(5,'Divya'),(6,'Suresh');
INSERT dbo.Seats (FlightId, SeatNo) VALUES (101,'12A'),(101,'12B'),(101,'12C'),(102,'5A'),(102,'5B');
GO

CREATE OR ALTER PROCEDURE dbo.usp_BookSeat
    @FlightId INT, @SeatNo VARCHAR(4), @PassengerId INT, @Fare DECIMAL(10,2),
    @Delay VARCHAR(8) = NULL            -- e.g. '00:00:10'
AS
BEGIN
    SET NOCOUNT ON;
    BEGIN TRY
        BEGIN TRAN;
        IF NOT EXISTS (SELECT 1 FROM dbo.Seats WHERE FlightId=@FlightId AND SeatNo=@SeatNo AND Status='AVAILABLE')
            THROW 50010, 'Seat is not available.', 1;

        IF @Delay IS NOT NULL WAITFOR DELAY @Delay;      

        INSERT dbo.Bookings (FlightId, SeatNo, PassengerId, Fare) VALUES (@FlightId, @SeatNo, @PassengerId, @Fare);
        UPDATE dbo.Seats SET Status='BOOKED' WHERE FlightId=@FlightId AND SeatNo=@SeatNo;
        COMMIT TRAN;
        PRINT CONCAT('Booked seat ', @SeatNo, ' for passenger ', @PassengerId);
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRAN;
        THROW;
    END CATCH
END
GO

CREATE OR ALTER PROCEDURE dbo.usp_BookSeat_Safe
    @FlightId INT, @SeatNo VARCHAR(4), @PassengerId INT, @Fare DECIMAL(10,2), @Delay VARCHAR(8) = NULL
AS
BEGIN
    SET NOCOUNT ON; SET XACT_ABORT ON;
    BEGIN TRY
        BEGIN TRAN;
        UPDATE dbo.Seats SET Status='BOOKED'                       
        WHERE FlightId=@FlightId AND SeatNo=@SeatNo AND Status='AVAILABLE';
        IF @@ROWCOUNT = 0 THROW 50010, 'Seat is not available.', 1;
        IF @Delay IS NOT NULL WAITFOR DELAY @Delay;
        INSERT dbo.Bookings (FlightId, SeatNo, PassengerId, Fare) VALUES (@FlightId, @SeatNo, @PassengerId, @Fare);
        COMMIT TRAN;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRAN;
        THROW;
    END CATCH
END
GO

CREATE OR ALTER PROCEDURE dbo.usp_ResetSeat AS
BEGIN
    DELETE dbo.Bookings WHERE FlightId=101 AND SeatNo='12A';
    UPDATE dbo.Seats SET Status='AVAILABLE' WHERE FlightId=101 AND SeatNo='12A';
END
GO

EXEC dbo.usp_ResetSeat;
EXEC dbo.usp_BookSeat 101,'12A',1,6500;
BEGIN TRY EXEC dbo.usp_BookSeat 101,'12A',2,6500; END TRY
BEGIN CATCH SELECT ERROR_MESSAGE() AS SecondBookingResult; END CATCH
SELECT * FROM dbo.Bookings; SELECT * FROM dbo.Seats WHERE FlightId=101;
GO

