-- ─────────────────────────────────────────────────────────────
-- Schema: Sistema de Gestión de Inventario
-- Compatible con AWS RDS MySQL 8.x
-- ─────────────────────────────────────────────────────────────

CREATE DATABASE IF NOT EXISTS inventario
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE inventario;

-- ─────────────────────────────────────────────────────────────
-- Tabla 1: productos
-- Almacena el catálogo de productos con su stock actual
-- ─────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS productos (
    id           INT          AUTO_INCREMENT PRIMARY KEY,
    nombre       VARCHAR(120) NOT NULL,
    categoria    VARCHAR(80)  NOT NULL,
    cantidad     INT          NOT NULL DEFAULT 0,
    precio       DECIMAL(10,2) NOT NULL,
    stock_minimo INT          NOT NULL DEFAULT 5,
    creado_en    TIMESTAMP    DEFAULT CURRENT_TIMESTAMP,
    actualizado_en TIMESTAMP  DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- ─────────────────────────────────────────────────────────────
-- Tabla 2: movimientos
-- Registra cada entrada o salida de inventario
-- Relacionada con productos mediante llave foránea
-- ─────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS movimientos (
    id          INT         AUTO_INCREMENT PRIMARY KEY,
    producto_id INT         NOT NULL,
    tipo        ENUM('entrada', 'salida') NOT NULL,
    cantidad    INT         NOT NULL,
    descripcion VARCHAR(255) DEFAULT '',
    fecha       TIMESTAMP   DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_mov_producto
        FOREIGN KEY (producto_id) REFERENCES productos(id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

-- ─────────────────────────────────────────────────────────────
-- Tabla 3: alertas
-- Guarda alertas generadas automáticamente cuando el stock
-- de un producto cae por debajo del mínimo configurado
-- ─────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS alertas (
    id          INT          AUTO_INCREMENT PRIMARY KEY,
    producto_id INT          NOT NULL,
    mensaje     VARCHAR(255) NOT NULL,
    resuelta    TINYINT(1)   DEFAULT 0,
    creada_en   TIMESTAMP    DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_alerta_producto
        FOREIGN KEY (producto_id) REFERENCES productos(id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

-- ─────────────────────────────────────────────────────────────
-- Datos de ejemplo para pruebas
-- ─────────────────────────────────────────────────────────────
INSERT INTO productos (nombre, categoria, cantidad, precio, stock_minimo) VALUES
('Laptop Dell XPS',    'Electrónica',  10, 1299.99, 3),
('Mouse Logitech',     'Periféricos',  50,   25.00, 10),
('Teclado Mecánico',   'Periféricos',   8,   89.99,  5),
('Monitor 24"',        'Electrónica',   4,  299.99,  2),
('Cable HDMI 2m',      'Accesorios',  100,    8.50, 20);
