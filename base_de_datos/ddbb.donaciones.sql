CREATE DATABASE IF NOT EXISTS donaciones CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE donaciones;

CREATE TABLE donante (
    id_donante INT PRIMARY KEY AUTO_INCREMENT,
    nombre VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    departamento VARCHAR(50),
    contrasena VARCHAR(255) NOT NULL
);

CREATE TABLE programa (
    id_programa INT PRIMARY KEY AUTO_INCREMENT,
    nombre VARCHAR(100) NOT NULL,
    aldea VARCHAR(100)
);

CREATE TABLE metodo_pago (
    id_metodo INT PRIMARY KEY AUTO_INCREMENT,
    nombre VARCHAR(50) NOT NULL,      -- QR, billetera móvil, tarjeta, transferencia
    pasarela VARCHAR(50)
);

CREATE TABLE compromiso (
    id_compromiso INT PRIMARY KEY AUTO_INCREMENT,
    id_donante INT NOT NULL,
    id_programa INT NOT NULL,
    monto DECIMAL(10,2) NOT NULL CHECK (monto > 0),
    frecuencia ENUM('unico','mensual','anual') NOT NULL,
    fecha_inicio DATE NOT NULL,
    estado ENUM('activo','pausado','cancelado') DEFAULT 'activo',
    FOREIGN KEY (id_donante) REFERENCES donante(id_donante) ON DELETE CASCADE,
    FOREIGN KEY (id_programa) REFERENCES programa(id_programa) ON DELETE CASCADE
);

CREATE TABLE pago (
    id_pago INT PRIMARY KEY AUTO_INCREMENT,
    id_compromiso INT NOT NULL,
    id_metodo INT NOT NULL,
    monto DECIMAL(10,2) NOT NULL CHECK (monto > 0),
    fecha DATE NOT NULL,
    estado ENUM('pendiente','exitoso','fallido') DEFAULT 'pendiente',
    comprobante VARCHAR(100) UNIQUE,
    conciliado BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (id_compromiso) REFERENCES compromiso(id_compromiso) ON DELETE CASCADE,
    FOREIGN KEY (id_metodo) REFERENCES metodo_pago(id_metodo)
);

CREATE TABLE reporte (
    id_reporte INT PRIMARY KEY AUTO_INCREMENT,
    id_programa INT NOT NULL,
    id_donante INT NOT NULL,
    fecha DATE NOT NULL,
    contenido TEXT,
    FOREIGN KEY (id_programa) REFERENCES programa(id_programa) ON DELETE CASCADE,
    FOREIGN KEY (id_donante) REFERENCES donante(id_donante) ON DELETE CASCADE
);

-- DATOS DE EJEMPLO PARA QUE TU PANTALLA NO SALGA VACÍA
INSERT INTO donante (nombre, email, departamento, contrasena) VALUES
('Alvin', 'alvin@test.com', 'La Paz', '1234'),
('Maria', 'maria@test.com', 'Cochabamba', '1234');

INSERT INTO programa (nombre, aldea) VALUES
('Acogimiento Familiar', 'La Paz'),
('Educación', 'Cochabamba'),
('Salud', 'Santa Cruz'),
('Nutrición', 'El Alto');

INSERT INTO metodo_pago (nombre, pasarela) VALUES
('QR', 'Banco'),
('Tarjeta', 'Visa'),
('Transferencia', 'Banco'),
('Billetera móvil', 'Tigo Money');

INSERT INTO compromiso (id_donante, id_programa, monto, frecuencia, fecha_inicio, estado) VALUES
(1, 1, 100.00, 'mensual', '2026-12-01', 'activo'),
(2, 1, 50.00, 'unico', '2026-12-01', 'pausado');

INSERT INTO pago (id_compromiso, id_metodo, monto, fecha, estado, comprobante, conciliado) VALUES
(1, 1, 100.00, '2026-12-02', 'exitoso', 'COMP-001', TRUE),
(2, 2, 50.00, '2026-12-03', 'exitoso', 'COMP-002', TRUE);