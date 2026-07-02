DROP DATABASE IF EXISTS hotel;
CREATE DATABASE hotel;
USE hotel;

-- 1. CREACIÓN DE ESTRUCTURA
CREATE TABLE Usuarios (
    id_usuario INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    correo VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    rol ENUM('Recepcionista','Gerente','Administrador') NOT NULL,
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE Clientes (
    id_cliente INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    apellido VARCHAR(100),
    correo VARCHAR(100) UNIQUE,
    telefono VARCHAR(20),
    tarjeta VARCHAR(20) NOT NULL,
    tipo ENUM('Individual','Empresa') DEFAULT 'Individual'
);

CREATE TABLE Empresas (
    id_empresa INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(150) NOT NULL,
    rfc VARCHAR(20) UNIQUE NOT NULL,
    correo VARCHAR(100),
    telefono VARCHAR(20),
    descuento DECIMAL(5,2) DEFAULT 0.00
);

CREATE TABLE Habitaciones (
    id_habitacion INT AUTO_INCREMENT PRIMARY KEY,
    numero VARCHAR(10) UNIQUE NOT NULL,
    tipo ENUM('Sencilla','Doble','Suite') NOT NULL,
    fumador BOOLEAN DEFAULT FALSE,
    precio DECIMAL(10,2) NOT NULL,
    estado ENUM('Disponible','Ocupada','Mantenimiento') DEFAULT 'Disponible'
);

CREATE TABLE Reservas (
    id_reserva INT AUTO_INCREMENT PRIMARY KEY,
    id_cliente INT,
    id_empresa INT,
    id_habitacion INT NOT NULL,
    fecha_inicio DATETIME NOT NULL,
    fecha_fin DATETIME NOT NULL,
    estado ENUM('Activa','Cancelada','No-Show','Finalizada') DEFAULT 'Activa',
    FOREIGN KEY (id_cliente) REFERENCES Clientes(id_cliente) ON DELETE SET NULL,
    FOREIGN KEY (id_empresa) REFERENCES Empresas(id_empresa) ON DELETE SET NULL,
    FOREIGN KEY (id_habitacion) REFERENCES Habitaciones(id_habitacion)
);

CREATE TABLE Facturas (
    id_factura INT AUTO_INCREMENT PRIMARY KEY,
    id_reserva INT NOT NULL,
    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    monto_total DECIMAL(10,2) NOT NULL,
    tipo ENUM('Individual','Mensual') DEFAULT 'Individual',
    FOREIGN KEY (id_reserva) REFERENCES Reservas(id_reserva)
);

CREATE TABLE Consumos (
    id_consumo INT AUTO_INCREMENT PRIMARY KEY,
    id_reserva INT NOT NULL,
    tipo VARCHAR(50) DEFAULT 'Otro',
    descripcion VARCHAR(200),
    monto DECIMAL(10,2) NOT NULL,
    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_reserva) REFERENCES Reservas(id_reserva)
);

-- 2. INSERCIÓN DE DATOS SEMILLA
INSERT INTO Usuarios (nombre, correo, password, rol) VALUES
('Alberto', 'beto@hotel.com', 'admin123', 'Administrador'),
('Ana López', 'ana@hotel.com', '1234', 'Recepcionista'),
('Carlos Pérez', 'carlos@hotel.com', 'abcd', 'Gerente');

INSERT INTO Clientes (nombre, apellido, correo, telefono, tarjeta, tipo) VALUES
('Juan', 'Martínez', 'juan@gmail.com', '5551234567', '4111111111111111', 'Individual'),
('María', 'Gómez', 'maria@gmail.com', '5559876543', '4222222222222222', 'Individual');

INSERT INTO Empresas (nombre, rfc, correo, telefono, descuento) VALUES
('TechCorp SA', 'TCS123456789', 'contacto@techcorp.com', '5551112233', 10.00);

-- 3. PROCEDIMIENTO PARA 300 HABITACIONES
DELIMITER $$
DROP PROCEDURE IF EXISTS PopularHabitaciones$$
CREATE PROCEDURE PopularHabitaciones()
BEGIN
    DECLARE i INT DEFAULT 1;
    DECLARE piso INT;
    DECLARE correlativo INT;
    DECLARE num_hab VARCHAR(10);
    DECLARE v_tipo VARCHAR(20);
    DECLARE v_precio DECIMAL(10,2);
    DECLARE v_fumador BOOLEAN;

    WHILE i <= 300 DO
        SET piso = CEIL(i / 20);
        SET correlativo = i - ((piso - 1) * 20);
        SET num_hab = CONCAT(piso, LPAD(correlativo, 2, '0'));

        IF i % 5 = 0 THEN
            SET v_tipo = 'Suite'; SET v_precio = 2500.00; SET v_fumador = FALSE;
        ELSEIF i % 2 = 0 THEN
            SET v_tipo = 'Doble'; SET v_precio = 1200.00; SET v_fumador = (i % 4 = 0);
        ELSE
            SET v_tipo = 'Sencilla'; SET v_precio = 800.00; SET v_fumador = FALSE;
        END IF;

        INSERT INTO Habitaciones (numero, tipo, fumador, precio, estado)
        VALUES (num_hab, v_tipo, v_fumador, v_precio, 'Disponible');

        SET i = i + 1;
    END WHILE;
END$$
DELIMITER ;

CALL PopularHabitaciones();
DROP PROCEDURE IF EXISTS PopularHabitaciones;