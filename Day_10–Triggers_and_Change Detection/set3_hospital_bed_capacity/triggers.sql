USE HospitalBeds;
GO
CREATE OR ALTER TRIGGER dbo.trg_admissions_capacity
ON dbo.admissions
AFTER INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    IF NOT EXISTS (SELECT 1 FROM inserted WHERE discharged_at IS NULL) RETURN;
    DECLARE @msg NVARCHAR(500) = (
        SELECT STRING_AGG(CONCAT(w.ward_name, ' is full: capacity ', w.capacity, ', occupied would be ', o.occupied), '; ')
        FROM dbo.wards w
        JOIN (SELECT ward_id, COUNT(*) AS occupied
              FROM dbo.admissions
              WHERE discharged_at IS NULL
              GROUP BY ward_id) o ON o.ward_id = w.ward_id
        WHERE o.occupied > w.capacity
          AND w.ward_id IN (SELECT ward_id FROM inserted WHERE discharged_at IS NULL));
    IF @msg IS NOT NULL
    BEGIN
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        THROW 50001, @msg, 1;
    END;
END;
GO
CREATE OR ALTER TRIGGER dbo.trg_admissions_audit
ON dbo.admissions
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;
    INSERT dbo.admission_audit (admission_id, action, patient_name, old_ward_id, new_ward_id, old_discharged_at, new_discharged_at)
    SELECT COALESCE(i.admission_id, d.admission_id),
           CASE WHEN i.admission_id IS NOT NULL AND d.admission_id IS NOT NULL THEN 'UPDATE'
                WHEN i.admission_id IS NOT NULL THEN 'INSERT'
                ELSE 'DELETE' END,
           COALESCE(i.patient_name, d.patient_name),
           d.ward_id, i.ward_id, d.discharged_at, i.discharged_at
    FROM inserted i
    FULL OUTER JOIN deleted d ON d.admission_id = i.admission_id;
END;
GO
CREATE OR ALTER TRIGGER dbo.trg_admission_audit_immutable
ON dbo.admission_audit
INSTEAD OF UPDATE, DELETE
AS
BEGIN
    THROW 50002, 'admission_audit is append-only.', 1;
END;
GO
