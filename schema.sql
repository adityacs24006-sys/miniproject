-- ═══════════════════════════════════════════════════════
--  Resort Management System — PostgreSQL Schema
-- ═══════════════════════════════════════════════════════

CREATE DATABASE resort_db;
\c resort_db;

-- ── Guests ──────────────────────────────────────────────
CREATE TABLE guests (
    id          SERIAL PRIMARY KEY,
    first_name  VARCHAR(100) NOT NULL,
    last_name   VARCHAR(100) NOT NULL,
    email       VARCHAR(200) UNIQUE NOT NULL,
    phone       VARCHAR(20),
    id_type     VARCHAR(50)  DEFAULT 'passport',   -- passport | aadhar | license
    id_number   VARCHAR(100),
    nationality VARCHAR(100) DEFAULT 'Indian',
    created_at  TIMESTAMP    DEFAULT NOW()
);

-- ── Rooms ───────────────────────────────────────────────
CREATE TABLE rooms (
    id              SERIAL PRIMARY KEY,
    room_number     VARCHAR(10)   UNIQUE NOT NULL,
    room_type       VARCHAR(50)   NOT NULL,         -- standard | deluxe | suite | villa
    floor           INTEGER       DEFAULT 1,
    capacity        INTEGER       DEFAULT 2,
    price_per_night NUMERIC(10,2) NOT NULL,
    amenities       TEXT          DEFAULT '',
    status          VARCHAR(20)   DEFAULT 'available', -- available | occupied | maintenance
    created_at      TIMESTAMP     DEFAULT NOW()
);

-- ── Bookings ────────────────────────────────────────────
CREATE TABLE bookings (
    id               SERIAL PRIMARY KEY,
    guest_id         INTEGER       REFERENCES guests(id) ON DELETE CASCADE,
    room_id          INTEGER       REFERENCES rooms(id)  ON DELETE CASCADE,
    check_in         DATE          NOT NULL,
    check_out        DATE          NOT NULL,
    adults           INTEGER       DEFAULT 1,
    children         INTEGER       DEFAULT 0,
    total_amount     NUMERIC(12,2) NOT NULL,
    special_requests TEXT          DEFAULT '',
    status           VARCHAR(20)   DEFAULT 'confirmed',  -- confirmed | checked_in | checked_out | cancelled
    created_at       TIMESTAMP     DEFAULT NOW(),
    CONSTRAINT chk_dates CHECK (check_out > check_in)
);

-- ── Staff ───────────────────────────────────────────────
CREATE TABLE staff (
    id          SERIAL PRIMARY KEY,
    first_name  VARCHAR(100) NOT NULL,
    last_name   VARCHAR(100) NOT NULL,
    email       VARCHAR(200) UNIQUE NOT NULL,
    phone       VARCHAR(20),
    department  VARCHAR(100),                         -- housekeeping | front_desk | restaurant | maintenance | security
    position    VARCHAR(100),
    salary      NUMERIC(10,2),
    hire_date   DATE         DEFAULT CURRENT_DATE,
    status      VARCHAR(20)  DEFAULT 'active',        -- active | inactive | on_leave
    created_at  TIMESTAMP    DEFAULT NOW()
);

-- ═══════════════════════════════════════════════════════
--  Seed Data
-- ═══════════════════════════════════════════════════════

-- Rooms
INSERT INTO rooms (room_number, room_type, floor, capacity, price_per_night, amenities, status) VALUES
('101', 'standard', 1, 2, 3500,  'AC, TV, WiFi, Hot Water',              'available'),
('102', 'standard', 1, 2, 3500,  'AC, TV, WiFi, Hot Water',              'occupied'),
('103', 'deluxe',   1, 3, 5500,  'AC, TV, WiFi, Mini Bar, Balcony',      'available'),
('201', 'deluxe',   2, 2, 5500,  'AC, TV, WiFi, Mini Bar, City View',    'available'),
('202', 'suite',    2, 4, 9500,  'AC, TV, WiFi, Jacuzzi, Living Room',   'occupied'),
('203', 'suite',    2, 4, 9500,  'AC, TV, WiFi, Jacuzzi, Sea View',      'maintenance'),
('301', 'villa',    3, 6, 18000, 'Private Pool, Full Kitchen, Garden',   'available'),
('302', 'villa',    3, 6, 18000, 'Private Pool, Butler Service, Terrace','available');

-- Guests
INSERT INTO guests (first_name, last_name, email, phone, id_type, id_number, nationality) VALUES
('Arjun',  'Sharma',  'arjun.sharma@email.com',  '9876543210', 'aadhar',   '1234-5678-9012', 'Indian'),
('Priya',  'Patel',   'priya.patel@email.com',   '9123456780', 'passport', 'P1234567',       'Indian'),
('Rahul',  'Mehta',   'rahul.mehta@email.com',   '9988776655', 'license',  'DL-MH-2019-123', 'Indian'),
('Sanya',  'Gupta',   'sanya.gupta@email.com',   '8877665544', 'aadhar',   '9876-5432-1098', 'Indian'),
('Vikram', 'Singh',   'vikram.singh@email.com',  '7766554433', 'passport', 'P7654321',       'Indian');

-- Bookings
INSERT INTO bookings (guest_id, room_id, check_in, check_out, adults, children, total_amount, status) VALUES
(1, 2, CURRENT_DATE - 2, CURRENT_DATE + 3, 2, 0, 17500,  'confirmed'),
(2, 5, CURRENT_DATE - 1, CURRENT_DATE + 5, 3, 1, 57000,  'confirmed'),
(3, 1, CURRENT_DATE + 5, CURRENT_DATE + 8, 2, 0, 10500,  'confirmed'),
(4, 3, CURRENT_DATE - 5, CURRENT_DATE - 1, 2, 1, 22000,  'checked_out'),
(5, 7, CURRENT_DATE + 2, CURRENT_DATE + 7, 4, 2, 90000,  'confirmed');

-- Staff
INSERT INTO staff (first_name, last_name, email, phone, department, position, salary, hire_date, status) VALUES
('Ramesh',   'Kumar',   'ramesh.k@resort.com',   '9001002001', 'front_desk',   'Front Desk Manager',      55000, '2022-01-15', 'active'),
('Sunita',   'Devi',    'sunita.d@resort.com',   '9001002002', 'housekeeping', 'Head Housekeeper',        38000, '2021-06-01', 'active'),
('Amit',     'Verma',   'amit.v@resort.com',     '9001002003', 'restaurant',   'Head Chef',               65000, '2020-03-10', 'active'),
('Kavita',   'Nair',    'kavita.n@resort.com',   '9001002004', 'front_desk',   'Receptionist',            28000, '2023-08-20', 'active'),
('Deepak',   'Yadav',   'deepak.y@resort.com',   '9001002005', 'maintenance',  'Maintenance Engineer',    32000, '2022-11-05', 'active'),
('Lakshmi',  'Pillai',  'lakshmi.p@resort.com',  '9001002006', 'restaurant',   'Waiter',                  22000, '2023-01-15', 'active'),
('Mohan',    'Das',     'mohan.d@resort.com',    '9001002007', 'security',     'Security Guard',          25000, '2021-09-12', 'active'),
('Anita',    'Joshi',   'anita.j@resort.com',    '9001002008', 'housekeeping', 'Room Attendant',          20000, '2024-02-01', 'active');
