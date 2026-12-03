-- Create initial schema
CREATE TABLE IF NOT EXISTS time_slots (
    id_time_slot TINYINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    CONSTRAINT chk_time_order CHECK (end_time > start_time)
);

CREATE TABLE IF NOT EXISTS rooms (
    id_room SMALLINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS reservations (
    id_reservation INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    id_room SMALLINT UNSIGNED NOT NULL,
    date DATE NOT NULL,
    id_start_slot TINYINT UNSIGNED NOT NULL,
    id_end_slot TINYINT UNSIGNED NOT NULL,
    
    CONSTRAINT fk_reservation_room 
        FOREIGN KEY (id_room) REFERENCES nido_db.rooms(id_room)
        ON DELETE CASCADE,
    CONSTRAINT fk_reservation_start_slot 
        FOREIGN KEY (id_start_slot) REFERENCES nido_db.time_slots(id_time_slot),
    CONSTRAINT fk_reservation_end_slot 
        FOREIGN KEY (id_end_slot) REFERENCES nido_db.time_slots(id_time_slot),
    CONSTRAINT chk_slot_order 
        CHECK (id_end_slot >= id_start_slot)
);

-- Insert day hours
INSERT IGNORE INTO nido_db.time_slots (start_time, end_time) VALUES
('00:00:00', '01:00:00'),
('01:00:00', '02:00:00'),
('02:00:00', '03:00:00'),
('03:00:00', '04:00:00'),
('04:00:00', '05:00:00'),
('05:00:00', '06:00:00'),
('06:00:00', '07:00:00'),
('07:00:00', '08:00:00'),
('08:00:00', '09:00:00'),
('09:00:00', '10:00:00'),
('10:00:00', '11:00:00'),
('11:00:00', '12:00:00'),
('12:00:00', '13:00:00'),
('13:00:00', '14:00:00'),
('14:00:00', '15:00:00'),
('15:00:00', '16:00:00'),
('16:00:00', '17:00:00'),
('17:00:00', '18:00:00'),
('18:00:00', '19:00:00'),
('19:00:00', '20:00:00'),
('20:00:00', '21:00:00'),
('21:00:00', '22:00:00'),
('22:00:00', '23:00:00'),
('23:00:00', '24:00:00');

-- Insert default rooms
INSERT IGNORE INTO nido_db.rooms (name) VALUES
('Roble'),
('Pino'),
('Olivo'),
('Sauce'),
('Cedro');

-- Create users table
CREATE TABLE IF NOT EXISTS users (
    id_user INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
