-- NIDO: migración 001
-- Alinea reservations con el modelo utilizado por FastAPI.
-- La tabla reservations debe estar vacía antes de ejecutar esta migración.

ALTER TABLE reservations
    DROP FOREIGN KEY fk_reservation_start_slot,
    DROP FOREIGN KEY fk_reservation_end_slot,
    DROP CHECK chk_slot_order,
    DROP INDEX fk_reservation_start_slot,
    DROP INDEX fk_reservation_end_slot,
    DROP COLUMN id_start_slot,
    DROP COLUMN id_end_slot,
    ADD COLUMN start_time TIME NOT NULL,
    ADD COLUMN end_time TIME NOT NULL,
    ADD COLUMN status VARCHAR(16) NOT NULL DEFAULT 'confirmed',
    ADD CONSTRAINT chk_reservation_time_order CHECK (end_time > start_time);

CREATE TABLE IF NOT EXISTS users (
    id_user INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
