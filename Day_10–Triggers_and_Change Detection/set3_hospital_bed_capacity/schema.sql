IF DB_ID('HospitalBeds') IS NULL CREATE DATABASE HospitalBeds;
GO
USE HospitalBeds;
GO
DROP TABLE IF EXISTS dbo.admission_audit, dbo.admissions, dbo.wards;
GO
CREATE TABLE dbo.wards (
    ward_id INT PRIMARY KEY,
    ward_name NVARCHAR(50) NOT NULL,
    capacity INT NOT NULL CHECK (capacity > 0)
);
CREATE TABLE dbo.admissions (
    admission_id INT IDENTITY PRIMARY KEY,
    patient_name NVARCHAR(100) NOT NULL,
    ward_id INT NOT NULL REFERENCES dbo.wards(ward_id),
    admitted_at DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
    discharged_at DATETIME2 NULL
);
CREATE TABLE dbo.admission_audit (
    audit_id INT IDENTITY PRIMARY KEY,
    admission_id INT NOT NULL,
    action VARCHAR(10) NOT NULL,
    patient_name NVARCHAR(100) NULL,
    old_ward_id INT NULL,
    new_ward_id INT NULL,
    old_discharged_at DATETIME2 NULL,
    new_discharged_at DATETIME2 NULL,
    changed_by SYSNAME NOT NULL DEFAULT ORIGINAL_LOGIN(),
    changed_at DATETIME2 NOT NULL DEFAULT SYSDATETIME()
);
GO
INSERT dbo.wards (ward_id, ward_name, capacity) VALUES (1,'ICU',3),(2,'General',10);
GO
