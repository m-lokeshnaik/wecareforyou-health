-- WeCareForYou Healthcare Application - MySQL Schema
-- Run: mysql -u root -p < schema.sql

CREATE DATABASE IF NOT EXISTS wecareforyou
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE wecareforyou;

-- ---------------------------------------------------------------------------
-- app_users: central auth table for admin, doctor, and patient accounts
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS app_users (
  id            INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  email         VARCHAR(255) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  role          ENUM('admin', 'doctor', 'patient') NOT NULL,
  is_active     TINYINT(1) NOT NULL DEFAULT 1,
  created_at    TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at    TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_users_role (role),
  INDEX idx_users_active (is_active)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------------
-- patients: profile linked 1:1 to a user with role = patient
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS patients (
  id              INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  user_id         INT UNSIGNED NOT NULL UNIQUE,
  full_name       VARCHAR(150) NOT NULL,
  date_of_birth   DATE NULL,
  gender          ENUM('male', 'female', 'other', 'prefer_not_to_say') NULL,
  mobile_number   VARCHAR(20) NULL,
  medical_history TEXT NULL,
  created_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_patients_user
    FOREIGN KEY (user_id) REFERENCES app_users(id)
    ON DELETE CASCADE
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------------
-- doctors: profile linked 1:1 to a user with role = doctor
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS doctors (
  id              INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  user_id         INT UNSIGNED NOT NULL UNIQUE,
  full_name       VARCHAR(150) NOT NULL,
  specialty       VARCHAR(120) NOT NULL,
  experience_years INT UNSIGNED NOT NULL DEFAULT 0,
  qualification   VARCHAR(150) NULL,
  designation     VARCHAR(150) NULL,
  is_available    TINYINT(1) NOT NULL DEFAULT 1,
  created_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_doctors_user
    FOREIGN KEY (user_id) REFERENCES app_users(id)
    ON DELETE CASCADE,
  INDEX idx_doctors_specialty (specialty),
  INDEX idx_doctors_available (is_available)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------------
-- appointments: patient requests / scheduled visits with a doctor
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS appointments (
  id               INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  patient_id       INT UNSIGNED NOT NULL,
  doctor_id        INT UNSIGNED NOT NULL,
  appointment_date DATE NOT NULL,
  appointment_time TIME NOT NULL,
  symptoms         TEXT NULL,
  visit_nature     VARCHAR(120) NULL,
  status           ENUM(
    'pending',
    'confirmed',
    'completed',
    'cancelled',
    'rejected'
  ) NOT NULL DEFAULT 'pending',
  created_at       TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at       TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_appointments_patient
    FOREIGN KEY (patient_id) REFERENCES patients(id)
    ON DELETE CASCADE,
  CONSTRAINT fk_appointments_doctor
    FOREIGN KEY (doctor_id) REFERENCES doctors(id)
    ON DELETE CASCADE,
  INDEX idx_appointments_date (appointment_date),
  INDEX idx_appointments_status (status),
  INDEX idx_appointments_doctor_date (doctor_id, appointment_date)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------------
-- consultations: clinical notes captured when an appointment is completed
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS consultations (
  id                    INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  appointment_id        INT UNSIGNED NOT NULL UNIQUE,
  current_symptoms      TEXT NULL,
  physical_examination  TEXT NULL,
  treatment_plan        TEXT NULL,
  diagnosis             TEXT NULL,
  created_at            TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at            TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_consultations_appointment
    FOREIGN KEY (appointment_id) REFERENCES appointments(id)
    ON DELETE CASCADE
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------------
-- prescriptions: medicines prescribed during a consultation
-- dosage example: 0-0-1  |  timing: AF (after food) / BF (before food)
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS prescriptions (
  id               INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  consultation_id  INT UNSIGNED NOT NULL,
  medicine_name    VARCHAR(200) NOT NULL,
  dosage           VARCHAR(50) NOT NULL DEFAULT '0-0-1',
  timing           ENUM('AF', 'BF') NOT NULL DEFAULT 'AF',
  duration_days    INT UNSIGNED NULL,
  notes            TEXT NULL,
  created_at       TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_prescriptions_consultation
    FOREIGN KEY (consultation_id) REFERENCES consultations(id)
    ON DELETE CASCADE,
  INDEX idx_prescriptions_consultation (consultation_id)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------------
-- medical_tests: tests recommended or ordered during a consultation
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS medical_tests (
  id               INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  consultation_id  INT UNSIGNED NOT NULL,
  test_name        VARCHAR(200) NOT NULL,
  status           ENUM('recommended', 'scheduled', 'completed', 'cancelled')
                   NOT NULL DEFAULT 'recommended',
  notes            TEXT NULL,
  result           TEXT NULL,
  created_at       TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at       TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_medical_tests_consultation
    FOREIGN KEY (consultation_id) REFERENCES consultations(id)
    ON DELETE CASCADE,
  INDEX idx_medical_tests_consultation (consultation_id),
  INDEX idx_medical_tests_status (status)
) ENGINE=InnoDB;
