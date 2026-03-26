-- ============================================================================
-- LIBRE_FERIA - Esquema de Base de Datos Unificado
-- E-Commerce Platform - Bootcamp Fullstack Python
-- ============================================================================
-- Este schema integra:
--   1. FUNDAMENTOS_RDBMS_SQL/modulo5_portfolio (modelo original e-commerce)
--   2. ORM/main/libre_feria (modelo Django existente)
--   3. Nuevos modelos para carrito y pedidos
-- ============================================================================

-- Eliminar tablas si existen (en orden inverso de dependencias)
DROP TABLE IF EXISTS detalle_pedido CASCADE;
DROP TABLE IF EXISTS pedido CASCADE;
DROP TABLE IF EXISTS carrito_item CASCADE;
DROP TABLE IF EXISTS carrito CASCADE;
DROP TABLE IF EXISTS producto CASCADE;
DROP TABLE IF EXISTS categoria CASCADE;
DROP TABLE IF EXISTS usuario CASCADE;

-- ============================================================================
-- 1. TABLA DE USUARIOS
-- ============================================================================
CREATE TABLE usuario (
    id_usuario SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    apellido VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    rol VARCHAR(20) CHECK (rol IN ('cliente', 'admin', 'vendedor')) DEFAULT 'cliente',
    telefono VARCHAR(15),
    direccion TEXT,
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    activo BOOLEAN DEFAULT TRUE
);

-- Índice para búsquedas por email
CREATE INDEX idx_usuario_email ON usuario(email);
-- Índice para filtrar por rol
CREATE INDEX idx_usuario_rol ON usuario(rol);

-- ============================================================================
-- 2. TABLA DE CATEGORÍAS
-- ============================================================================
CREATE TABLE categoria (
    id_categoria SERIAL PRIMARY KEY,
    nombre VARCHAR(100) UNIQUE NOT NULL,
    descripcion TEXT,
    activa BOOLEAN DEFAULT TRUE
);

-- ============================================================================
-- 3. TABLA DE PRODUCTOS
-- ============================================================================
CREATE TABLE producto (
    id_producto SERIAL PRIMARY KEY,
    nombre VARCHAR(200) NOT NULL,
    descripcion TEXT NOT NULL,
    precio NUMERIC(10,2) NOT NULL CHECK (precio > 0),
    stock INTEGER DEFAULT 0 CHECK (stock >= 0),
    id_categoria INTEGER REFERENCES categoria(id_categoria) ON DELETE SET NULL,
    id_vendedor INTEGER REFERENCES usuario(id_usuario) ON DELETE SET NULL,
    imagen_url VARCHAR(500),
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    activo BOOLEAN DEFAULT TRUE
);

-- Índices para búsquedas y filtros
CREATE INDEX idx_producto_categoria ON producto(id_categoria);
CREATE INDEX idx_producto_vendedor ON producto(id_vendedor);
CREATE INDEX idx_producto_nombre ON producto(nombre);
CREATE INDEX idx_producto_precio ON producto(precio);

-- ============================================================================
-- 4. TABLA DE CARRITO (sesional/temporal)
-- ============================================================================
CREATE TABLE carrito (
    id_carrito SERIAL PRIMARY KEY,
    id_usuario INTEGER REFERENCES usuario(id_usuario) ON DELETE CASCADE,
    session_key VARCHAR(100) UNIQUE,  -- Para carritos de usuarios no autenticados
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_actualizacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    activo BOOLEAN DEFAULT TRUE
);

-- Índice para búsqueda por sesión
CREATE INDEX idx_carrito_session ON carrito(session_key);
-- Índice para búsqueda por usuario
CREATE INDEX idx_carrito_usuario ON carrito(id_usuario);

-- ============================================================================
-- 5. TABLA DE ITEMS DEL CARRITO
-- ============================================================================
CREATE TABLE carrito_item (
    id_item SERIAL PRIMARY KEY,
    id_carrito INTEGER REFERENCES carrito(id_carrito) ON DELETE CASCADE,
    id_producto INTEGER REFERENCES producto(id_producto) ON DELETE CASCADE,
    cantidad INTEGER NOT NULL CHECK (cantidad > 0),
    fecha_agregado TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(id_carrito, id_producto)  -- Un producto solo una vez por carrito
);

-- Índice para búsqueda rápida
CREATE INDEX idx_carrito_item_carrito ON carrito_item(id_carrito);
CREATE INDEX idx_carrito_item_producto ON carrito_item(id_producto);

-- ============================================================================
-- 6. TABLA DE PEDIDOS
-- ============================================================================
CREATE TABLE pedido (
    id_pedido SERIAL PRIMARY KEY,
    id_usuario INTEGER REFERENCES usuario(id_usuario) ON DELETE SET NULL,
    numero_pedido VARCHAR(50) UNIQUE NOT NULL,
    estado VARCHAR(20) CHECK (estado IN ('pendiente', 'confirmado', 'enviado', 'entregado', 'cancelado')) DEFAULT 'pendiente',
    total NUMERIC(12,2) NOT NULL CHECK (total >= 0),
    direccion_envio TEXT,
    fecha_pedido TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_actualizacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Índices para consultas frecuentes
CREATE INDEX idx_pedido_usuario ON pedido(id_usuario);
CREATE INDEX idx_pedido_estado ON pedido(estado);
CREATE INDEX idx_pedido_fecha ON pedido(fecha_pedido);

-- ============================================================================
-- 7. TABLA DE DETALLE DE PEDIDO
-- ============================================================================
CREATE TABLE detalle_pedido (
    id_detalle SERIAL PRIMARY KEY,
    id_pedido INTEGER REFERENCES pedido(id_pedido) ON DELETE CASCADE,
    id_producto INTEGER REFERENCES producto(id_producto) ON DELETE RESTRICT,
    cantidad INTEGER NOT NULL CHECK (cantidad > 0),
    precio_unitario NUMERIC(10,2) NOT NULL CHECK (precio_unitario >= 0),
    subtotal NUMERIC(12,2) NOT NULL CHECK (subtotal >= 0)
);

-- Índices para agregaciones y reportes
CREATE INDEX idx_detalle_pedido ON detalle_pedido(id_pedido);
CREATE INDEX idx_detalle_producto ON detalle_pedido(id_producto);

-- ============================================================================
-- VISTAS ÚTILES PARA REPORTES
-- ============================================================================

-- Vista: Productos con stock crítico (menos de 5 unidades)
CREATE OR REPLACE VIEW vista_stock_critico AS
SELECT 
    p.id_producto,
    p.nombre,
    p.stock,
    c.nombre AS categoria,
    u.nombre AS vendedor
FROM producto p
LEFT JOIN categoria c ON p.id_categoria = c.id_categoria
LEFT JOIN usuario u ON p.id_vendedor = u.id_usuario
WHERE p.stock < 5 AND p.activo = TRUE;

-- Vista: Total de ventas por producto
CREATE OR REPLACE VIEW vista_ventas_por_producto AS
SELECT 
    p.id_producto,
    p.nombre,
    COALESCE(SUM(dp.cantidad), 0) AS total_vendido,
    COALESCE(SUM(dp.subtotal), 0) AS total_recaudado
FROM producto p
LEFT JOIN detalle_pedido dp ON p.id_producto = dp.id_producto
GROUP BY p.id_producto, p.nombre;

-- Vista: Pedidos con información completa
CREATE OR REPLACE VIEW vista_pedidos_completos AS
SELECT 
    pe.id_pedido,
    pe.numero_pedido,
    pe.estado,
    pe.total,
    pe.fecha_pedido,
    u.nombre || ' ' || u.apellido AS cliente,
    u.email AS email_cliente
FROM pedido pe
LEFT JOIN usuario u ON pe.id_usuario = u.id_usuario;

-- ============================================================================
-- TRIGGERS PARA MANTENCIÓN DE DATOS
-- ============================================================================

-- Trigger: Actualizar fecha_actualizacion en carrito
CREATE OR REPLACE FUNCTION actualizar_fecha_carrito()
RETURNS TRIGGER AS $$
BEGIN
    NEW.fecha_actualizacion = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_actualizar_carrito
BEFORE UPDATE ON carrito
FOR EACH ROW
EXECUTE FUNCTION actualizar_fecha_carrito();

-- Trigger: Actualizar fecha_actualizacion en pedido
CREATE OR REPLACE FUNCTION actualizar_fecha_pedido()
RETURNS TRIGGER AS $$
BEGIN
    NEW.fecha_actualizacion = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_actualizar_pedido
BEFORE UPDATE ON pedido
FOR EACH ROW
EXECUTE FUNCTION actualizar_fecha_pedido();

-- Trigger: Calcular subtotal automáticamente en detalle_pedido
CREATE OR REPLACE FUNCTION calcular_subtotal_detalle()
RETURNS TRIGGER AS $$
BEGIN
    NEW.subtotal = NEW.cantidad * NEW.precio_unitario;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_calcular_subtotal
BEFORE INSERT OR UPDATE ON detalle_pedido
FOR EACH ROW
EXECUTE FUNCTION calcular_subtotal_detalle();

-- ============================================================================
-- COMENTARIOS EN TABLAS (Documentación)
-- ============================================================================
COMMENT ON TABLE usuario IS 'Usuarios del sistema: clientes, admins y vendedores';
COMMENT ON TABLE categoria IS 'Categorías de productos del catálogo';
COMMENT ON TABLE producto IS 'Productos disponibles para la venta';
COMMENT ON TABLE carrito IS 'Carritos de compra activos (sesionales)';
COMMENT ON TABLE carrito_item IS 'Items individuales dentro de un carrito';
COMMENT ON TABLE pedido IS 'Pedidos realizados por los usuarios';
COMMENT ON TABLE detalle_pedido IS 'Detalle de productos por pedido';

-- ============================================================================
-- FIN DEL SCHEMA
-- ============================================================================
