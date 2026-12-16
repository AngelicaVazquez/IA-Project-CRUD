-- NIDO: migración 003
-- Añade propietario a reservas existentes sin asignar reservas antiguas a usuarios.
-- Ejecutar una sola vez en la base de datos existente.

ALTER TABLE reservations
    ADD COLUMN user_id INT UNSIGNED NULL,
    ADD INDEX idx_reservations_user_date (user_id, date),
    ADD CONSTRAINT fk_reservation_user
        FOREIGN KEY (user_id) REFERENCES users(id_user)
        ON DELETE SET NULL;
