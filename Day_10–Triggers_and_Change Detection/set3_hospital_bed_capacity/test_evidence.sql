USE HospitalBeds;
GO
INSERT dbo.admissions (patient_name, ward_id) VALUES ('Patient A', 1);
SELECT w.ward_name, w.capacity, COUNT(a.admission_id) AS occupied
FROM dbo.wards w LEFT JOIN dbo.admissions a ON a.ward_id = w.ward_id AND a.discharged_at IS NULL
GROUP BY w.ward_name, w.capacity;
GO
BEGIN TRY
    INSERT dbo.admissions (patient_name, ward_id) VALUES ('Patient B', 1), ('Patient C', 1), ('Patient D', 1);
END TRY
BEGIN CATCH
    SELECT ERROR_NUMBER() AS ErrorNumber, ERROR_MESSAGE() AS ErrorMessage;
END CATCH;
SELECT * FROM dbo.admissions;
SELECT * FROM dbo.admission_audit ORDER BY audit_id;
GO
INSERT dbo.admissions (patient_name, ward_id) VALUES ('Patient B', 1), ('Patient C', 1);
SELECT * FROM dbo.admissions;
GO
BEGIN TRY
    INSERT dbo.admissions (patient_name, ward_id) VALUES ('Patient D', 1);
END TRY
BEGIN CATCH
    SELECT ERROR_NUMBER() AS ErrorNumber, ERROR_MESSAGE() AS ErrorMessage;
END CATCH;
GO
UPDATE dbo.admissions SET discharged_at = SYSDATETIME() WHERE patient_name = 'Patient A';
INSERT dbo.admissions (patient_name, ward_id) VALUES ('Patient D', 1);
SELECT * FROM dbo.admissions;
GO
DELETE FROM dbo.admissions WHERE patient_name = 'Patient A';
SELECT * FROM dbo.admission_audit ORDER BY audit_id;
GO
BEGIN TRY
    UPDATE dbo.admission_audit SET action = 'X';
END TRY
BEGIN CATCH
    SELECT ERROR_NUMBER() AS ErrorNumber, ERROR_MESSAGE() AS ErrorMessage;
END CATCH;
GO
