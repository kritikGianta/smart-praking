DROP DATABASE IF EXISTS smart_parking;
CREATE DATABASE smart_parking;
USE smart_parking;

-- USERS
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    email VARCHAR(100) UNIQUE,
    password VARCHAR(100)
);

-- PARKING LOTS
CREATE TABLE parking_lots (
    id INT AUTO_INCREMENT PRIMARY KEY,
    location VARCHAR(255)
);

-- PARKING SLOTS
CREATE TABLE parking_slots (
    id INT AUTO_INCREMENT PRIMARY KEY,
    lot_id INT,
    slot_number INT,
    FOREIGN KEY (lot_id) REFERENCES parking_lots(id)
);

-- RESERVATIONS
CREATE TABLE reservations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    slot_id INT,
    date DATE,
    time_slot VARCHAR(50),
    status ENUM('Active', 'Cancelled') DEFAULT 'Active',
    reserved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (slot_id) REFERENCES parking_slots(id)
);

-- LOGS
CREATE TABLE logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    action VARCHAR(100),
    reservation_id INT,
    time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Trigger after reservation
DELIMITER //
CREATE TRIGGER log_reserve
AFTER INSERT ON reservations
FOR EACH ROW
BEGIN
  INSERT INTO logs(action, reservation_id) VALUES('Reserved', NEW.id);
END;
//
DELIMITER ;

-- Trigger on cancel
DELIMITER //
CREATE TRIGGER log_cancel
AFTER UPDATE ON reservations
FOR EACH ROW
BEGIN
  IF NEW.status = 'Cancelled' THEN
    INSERT INTO logs(action, reservation_id) VALUES('Cancelled', NEW.id);
  END IF;
END;
//
DELIMITER ;

-- Sample Data
INSERT INTO parking_lots(location) VALUES ('Lot A'), ('Lot B');
INSERT INTO parking_slots(lot_id, slot_number) VALUES
(1, 1), (1, 2), (2, 1), (2, 2);
