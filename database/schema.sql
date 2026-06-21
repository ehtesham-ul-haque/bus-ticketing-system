-- Bus Ticketing Management System
-- PostgreSQL Schema Script
-- This mirrors the SQLAlchemy models in backend/app/models
-- Note: When the FastAPI app starts, SQLAlchemy's create_all() will create
-- these tables automatically. This script is provided for submission /
-- manual database setup and for use with pgAdmin.

CREATE DATABASE bus_ticketing_db;

-- Connect to bus_ticketing_db before running the statements below.

CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(20),
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) DEFAULT 'customer',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT now()
);

CREATE TABLE buses (
    id SERIAL PRIMARY KEY,
    bus_name VARCHAR(100) NOT NULL,
    bus_number VARCHAR(50) UNIQUE NOT NULL,
    total_seats INTEGER NOT NULL,
    bus_type VARCHAR(50) NOT NULL
);

CREATE TABLE routes (
    id SERIAL PRIMARY KEY,
    source VARCHAR(100) NOT NULL,
    destination VARCHAR(100) NOT NULL,
    distance_km INTEGER NOT NULL
);

CREATE TABLE schedules (
    id SERIAL PRIMARY KEY,
    bus_id INTEGER NOT NULL REFERENCES buses(id),
    route_id INTEGER NOT NULL REFERENCES routes(id),
    departure_time VARCHAR(50) NOT NULL,
    arrival_time VARCHAR(50) NOT NULL,
    available_seats INTEGER NOT NULL
);

CREATE TABLE bookings (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    schedule_id INTEGER NOT NULL REFERENCES schedules(id),
    seat_number VARCHAR(20) NOT NULL,
    booking_status VARCHAR(20) NOT NULL DEFAULT 'Booked',
    booking_date TIMESTAMP WITH TIME ZONE DEFAULT now()
);

CREATE TABLE tickets (
    id SERIAL PRIMARY KEY,
    booking_id INTEGER NOT NULL UNIQUE REFERENCES bookings(id),
    ticket_number VARCHAR(50) UNIQUE NOT NULL,
    passenger_name VARCHAR(100) NOT NULL,
    seat_number VARCHAR(20) NOT NULL,
    status VARCHAR(20) DEFAULT 'Active',
    issued_at TIMESTAMP WITH TIME ZONE DEFAULT now()
);

CREATE TABLE payments (
    id SERIAL PRIMARY KEY,
    booking_id INTEGER NOT NULL UNIQUE REFERENCES bookings(id),
    amount FLOAT NOT NULL,
    payment_method VARCHAR(50) NOT NULL,
    payment_status VARCHAR(20) NOT NULL DEFAULT 'Pending',
    payment_date TIMESTAMP WITH TIME ZONE DEFAULT now()
);

CREATE INDEX idx_users_id ON users(id);
CREATE INDEX idx_buses_id ON buses(id);
CREATE INDEX idx_buses_bus_number ON buses(bus_number);
CREATE INDEX idx_routes_id ON routes(id);
CREATE INDEX idx_schedules_id ON schedules(id);
CREATE INDEX idx_bookings_id ON bookings(id);
CREATE INDEX idx_tickets_id ON tickets(id);
CREATE INDEX idx_payments_id ON payments(id);
