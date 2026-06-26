DROP DATABASE IF EXISTS hotel;
CREATE DATABASE hotel;
USE hotel;

-- usuarios

CREATE TABLE Usuarios (
    id_usuario INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    correo VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    rol ENUM('Recepcionista','Gerente','Administrador') NOT NULL,
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- clientes

CREATE TABLE Clientes (
    id_cliente INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    apellido VARCHAR(100),
    correo VARCHAR(100) UNIQUE,
    telefono VARCHAR(20),
    tarjeta VARCHAR(20) NOT NULL,
    tipo ENUM('Individual','Empresa') DEFAULT 'Individual'
);

-- empresas

CREATE TABLE Empresas (
    id_empresa INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(150) NOT NULL,
    rfc VARCHAR(20) UNIQUE NOT NULL,
    correo VARCHAR(100),
    telefono VARCHAR(20),
    descuento DECIMAL(5,2) DEFAULT 0.00
);


-- habitaciones

CREATE TABLE Habitaciones (
    id_habitacion INT AUTO_INCREMENT PRIMARY KEY,
    numero VARCHAR(10) UNIQUE NOT NULL,
    tipo ENUM('Sencilla','Doble','Suite') NOT NULL,
    fumador BOOLEAN DEFAULT FALSE,
    precio DECIMAL(10,2) NOT NULL,
    estado ENUM('Disponible','Ocupada','Mantenimiento') DEFAULT 'Disponible'
);

-- reservas

CREATE TABLE Reservas (
    id_reserva INT AUTO_INCREMENT PRIMARY KEY,
    id_cliente INT,
    id_empresa INT,
    id_habitacion INT NOT NULL,
    fecha_inicio DATE NOT NULL,
    fecha_fin DATE NOT NULL,
    estado ENUM('Activa','Cancelada','No-Show','Finalizada') DEFAULT 'Activa',
    FOREIGN KEY (id_cliente) REFERENCES Clientes(id_cliente),
    FOREIGN KEY (id_empresa) REFERENCES Empresas(id_empresa),
    FOREIGN KEY (id_habitacion) REFERENCES Habitaciones(id_habitacion)
);

-- facturas

CREATE TABLE Facturas (
    id_factura INT AUTO_INCREMENT PRIMARY KEY,
    id_reserva INT NOT NULL,
    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    monto_total DECIMAL(10,2) NOT NULL,
    tipo ENUM('Individual','Mensual') DEFAULT 'Individual',
    FOREIGN KEY (id_reserva) REFERENCES Reservas(id_reserva)
);

-- consumos

CREATE TABLE Consumos (
    id_consumo INT AUTO_INCREMENT PRIMARY KEY,
    id_reserva INT NOT NULL,
    tipo VARCHAR(50) DEFAULT 'Otro',
    descripcion VARCHAR(200),
    monto DECIMAL(10,2) NOT NULL,
    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_reserva) REFERENCES Reservas(id_reserva)
);

-- inserts de prueba

-- Datos semilla para acceso al sistema
INSERT INTO Usuarios (nombre, correo, password, rol) 
VALUES ('Alberto', 'beto@hotel.com', 'admin123', 'Administrador');



INSERT INTO Usuarios (nombre, correo, password, rol) VALUES
('Ana López', 'ana@hotel.com', '1234', 'Recepcionista'),
('Carlos Pérez', 'carlos@hotel.com', 'abcd', 'Gerente'),
('Laura Torres', 'laura@hotel.com', 'admin', 'Administrador');

INSERT INTO Clientes (nombre, apellido, correo, telefono, tarjeta, tipo) VALUES
('Juan', 'Martínez', 'juan@gmail.com', '5551234567', '4111111111111111', 'Individual'),
('María', 'Gómez', 'maria@gmail.com', '5559876543', '4222222222222222', 'Individual');

INSERT INTO Empresas (nombre, rfc, correo, telefono, descuento) VALUES
('TechCorp SA', 'TCS123456789', 'contacto@techcorp.com', '5551112233', 10.00),
('ViajesGlobal SA', 'VGS987654321', 'ventas@viajesglobal.com', '5554445566', 5.00);

INSERT INTO Habitaciones (numero, tipo, fumador, precio, estado) VALUES
('101', 'Sencilla', FALSE, 800.00, 'Disponible'),
('102', 'Doble', TRUE, 1200.00, 'Disponible'),
('201', 'Suite', FALSE, 2500.00, 'Disponible');

INSERT INTO Reservas (id_cliente, id_habitacion, fecha_inicio, fecha_fin, estado) VALUES
(1, 1, '2026-03-20', '2026-03-23', 'Activa');

INSERT INTO Reservas (id_empresa, id_habitacion, fecha_inicio, fecha_fin, estado) VALUES
(1, 2, '2026-03-25', '2026-03-28', 'Activa');

INSERT INTO Facturas (id_reserva, monto_total, tipo) VALUES
(1, 2400.00, 'Individual'),
(2, 3600.00, 'Mensual');

INSERT INTO Consumos (id_reserva, tipo, descripcion, monto) VALUES
(1, 'Spa', 'Servicio de spa', 500.00),
(1, 'Restaurante', 'Restaurante', 300.00),
(2, 'Transporte', 'Transporte aeropuerto', 800.00);

