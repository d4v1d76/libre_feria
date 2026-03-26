-- ============================================================================
-- LIBRE_FERIA - Script de Seed (Datos de Prueba)
-- ============================================================================
-- Este script inserta datos de prueba para desarrollo y testing
-- ============================================================================

-- ============================================================================
-- 1. USUARIOS DE PRUEBA
-- ============================================================================
-- Nota: Las contraseñas están hasheadas con Django make_password()
-- Password por defecto: 'admin123' para todos los usuarios
-- ============================================================================

INSERT INTO usuario (nombre, apellido, email, password_hash, rol, telefono, direccion, activo) VALUES
('Admin', 'Principal', 'admin@libreferia.cl', 'pbkdf2_sha256$600000$admin123$hash', 'admin', '+56 9 1111 1111', 'Av. Principal 123', TRUE),
('Juan', 'Pérez', 'juan.perez@email.com', 'pbkdf2_sha256$600000$admin123$hash', 'cliente', '+56 9 2222 2222', 'Calle Falsa 123', TRUE),
('María', 'González', 'maria.gonzalez@email.com', 'pbkdf2_sha256$600000$admin123$hash', 'cliente', '+56 9 3333 3333', 'Av. Siempre Viva 742', TRUE),
('Carlos', 'Rodríguez', 'carlos.rodriguez@email.com', 'pbkdf2_sha256$600000$admin123$hash', 'vendedor', '+56 9 4444 4444', 'Calle Comercio 456', TRUE),
('Ana', 'Martínez', 'ana.martinez@email.com', 'pbkdf2_sha256$600000$admin123$hash', 'vendedor', '+56 9 5555 5555', 'Av. Ventas 789', TRUE),
('Pedro', 'Sánchez', 'pedro.sanchez@email.com', 'pbkdf2_sha256$600000$admin123$hash', 'cliente', '+56 9 6666 6666', 'Calle Los Pinos 321', TRUE),
('Laura', 'Díaz', 'laura.diaz@email.com', 'pbkdf2_sha256$600000$admin123$hash', 'cliente', '+56 9 7777 7777', 'Av. del Mar 654', TRUE),
('Roberto', 'López', 'roberto.lopez@email.com', 'pbkdf2_sha256$600000$admin123$hash', 'cliente', '+56 9 8888 8888', 'Calle Mayor 987', TRUE);

-- ============================================================================
-- 2. CATEGORÍAS
-- ============================================================================

INSERT INTO categoria (nombre, descripcion, activa) VALUES
('Tecnología', 'Productos tecnológicos, gadgets y accesorios electrónicos', TRUE),
('Hogar', 'Artículos para el hogar y decoración', TRUE),
('Deportes', 'Equipamiento y ropa deportiva', TRUE),
('Alimentos', 'Alimentos y bebidas', TRUE),
('Libros', 'Libros físicos y digitales', TRUE),
('Ropa', 'Vestuario y accesorios de moda', TRUE),
('Juguetes', 'Juguetes y juegos para todas las edades', TRUE),
('Salud', 'Productos de salud y cuidado personal', TRUE);

-- ============================================================================
-- 3. PRODUCTOS
-- ============================================================================

INSERT INTO producto (nombre, descripcion, precio, stock, id_categoria, id_vendedor, imagen_url, activo) VALUES
-- Tecnología
('Auriculares Bluetooth Pro', 'Auriculares inalámbricos con cancelación de ruido y 30 horas de batería', 79990, 50, 1, 4, 'https://example.com/auriculares.jpg', TRUE),
('Teclado Mecánico RGB', 'Teclado mecánico gaming con switches azules y retroiluminación RGB', 45990, 30, 1, 4, 'https://example.com/teclado.jpg', TRUE),
('Mouse Gaming Inalámbrico', 'Mouse ergonómico de alta precisión con 16000 DPI', 35990, 40, 1, 5, 'https://example.com/mouse.jpg', TRUE),
('Monitor 27" 4K', 'Monitor UHD 4K con panel IPS y 144Hz', 299990, 15, 1, 4, 'https://example.com/monitor.jpg', TRUE),
('Webcam HD 1080p', 'Cámara web con micrófono integrado y enfoque automático', 29990, 60, 1, 5, 'https://example.com/webcam.jpg', TRUE),

-- Hogar
('Lámpara LED de Escritorio', 'Lámpara ajustable con 5 niveles de brillo y puerto USB', 15990, 100, 2, 4, 'https://example.com/lampara.jpg', TRUE),
('Cojín Decorativo Nórdico', 'Cojín de 45x45cm con diseños nórdicos', 8990, 200, 2, 5, 'https://example.com/cojin.jpg', TRUE),
('Organizador de Escritorio', 'Organizador de bambú con múltiples compartimentos', 12990, 80, 2, 4, 'https://example.com/organizador.jpg', TRUE),

-- Deportes
('Mat de Yoga Antideslizante', 'Mat de 6mm de espesor con superficie antideslizante', 19990, 70, 3, 5, 'https://example.com/mat-yoga.jpg', TRUE),
('Pesas Ajustables 5kg', 'Set de pesas ajustables de 2.5kg a 5kg', 34990, 45, 3, 4, 'https://example.com/pesas.jpg', TRUE),
('Botella Térmica 750ml', 'Botella de acero inoxidable que mantiene frío 24h y calor 12h', 14990, 150, 3, 5, 'https://example.com/botella.jpg', TRUE),

-- Alimentos
('Café de Especialidad 500g', 'Café de origen único, tostado medio', 12990, 100, 4, 4, 'https://example.com/cafe.jpg', TRUE),
('Mix de Frutos Secos 1kg', 'Mix premium con almendras, nueces, castañas y arándanos', 18990, 80, 4, 5, 'https://example.com/frutos-secos.jpg', TRUE),
('Chocolate Artesanal 200g', 'Chocolate 70% cacao, hecho a mano', 7990, 120, 4, 4, 'https://example.com/chocolate.jpg', TRUE),

-- Libros
('Python para Todos', 'Libro introductorio de programación en Python', 24990, 60, 5, 5, 'https://example.com/libro-python.jpg', TRUE),
('Clean Code', 'Libro sobre buenas prácticas de programación', 32990, 40, 5, 4, 'https://example.com/clean-code.jpg', TRUE),
('El Señor de los Anillos', 'Trilogía completa en un solo volumen', 29990, 35, 5, 5, 'https://example.com/lotr.jpg', TRUE),

-- Ropa
('Polera Básica Algodón', 'Polera 100% algodón, disponible en varios colores', 12990, 200, 6, 4, 'https://example.com/polera.jpg', TRUE),
('Jeans Slim Fit', 'Jeans de mezclilla stretch, corte slim fit', 29990, 100, 6, 5, 'https://example.com/jeans.jpg', TRUE),
('Zapatillas Urbanas', 'Zapatillas casuales con suela ergonómica', 39990, 80, 6, 4, 'https://example.com/zapatillas.jpg', TRUE),

-- Juguetes
('LEGO Star Wars Millennium Falcon', 'Set de 1351 piezas para mayores de 16 años', 89990, 25, 7, 5, 'https://example.com/lego.jpg', TRUE),
('Juego de Mesa Catan', 'Juego de estrategia para 3-4 jugadores', 34990, 50, 7, 4, 'https://example.com/catan.jpg', TRUE),

-- Salud
('Vitamina C 1000mg', 'Complemento de vitamina C, 60 tabletas', 9990, 150, 8, 5, 'https://example.com/vitamina-c.jpg', TRUE),
('Aceite Esencial Lavanda', 'Aceite esencial 100% natural, 30ml', 11990, 90, 8, 4, 'https://example.com/lavanda.jpg', TRUE);

-- ============================================================================
-- 4. ACTUALIZAR CONTRASEÑAS REALES DE DJANGO
-- ============================================================================
-- Ejecutar este comando en Django shell para crear usuarios correctamente:
-- from django.contrib.auth import get_user_model
-- from django.contrib.auth.hashers import make_password
-- Usuario = get_user_model()
-- Usuario.objects.filter(email='admin@libreferia.cl').update(password=make_password('admin123'))

-- ============================================================================
-- 5. VISTAS DE RESUMEN
-- ============================================================================

-- Productos más vendidos (una vez que haya pedidos)
CREATE OR REPLACE VIEW vista_productos_populares AS
SELECT 
    p.id_producto,
    p.nombre,
    p.precio,
    COALESCE(SUM(dp.cantidad), 0) AS total_vendido,
    COALESCE(SUM(dp.subtotal), 0) AS total_recaudado
FROM producto p
LEFT JOIN detalle_pedido dp ON p.id_producto = dp.id_producto
GROUP BY p.id_producto, p.nombre, p.precio
ORDER BY total_vendido DESC;

-- Resumen de ventas por vendedor
CREATE OR REPLACE VIEW vista_ventas_por_vendedor AS
SELECT 
    u.id_usuario,
    u.nombre || ' ' || u.apellido AS vendedor,
    COUNT(DISTINCT pe.id_pedido) AS total_pedidos,
    COALESCE(SUM(dp.subtotal), 0) AS total_vendido
FROM usuario u
LEFT JOIN producto p ON u.id_usuario = p.id_vendedor
LEFT JOIN detalle_pedido dp ON p.id_producto = dp.id_producto
LEFT JOIN pedido pe ON dp.id_pedido = pe.id_pedido
WHERE u.rol = 'vendedor'
GROUP BY u.id_usuario, u.nombre, u.apellido
ORDER BY total_vendido DESC;

-- Estado actual de pedidos
CREATE OR REPLACE VIEW vista_estado_pedidos AS
SELECT 
    pe.numero_pedido,
    u.nombre || ' ' || u.apellido AS cliente,
    pe.estado,
    pe.total,
    pe.fecha_pedido,
    COUNT(dp.id_detalle) AS cantidad_items
FROM pedido pe
JOIN usuario u ON pe.id_usuario = u.id_usuario
LEFT JOIN detalle_pedido dp ON pe.id_pedido = dp.id_pedido
GROUP BY pe.numero_pedido, u.nombre, u.apellido, pe.estado, pe.total, pe.fecha_pedido
ORDER BY pe.fecha_pedido DESC;

-- ============================================================================
-- FIN DEL SCRIPT DE SEED
-- ============================================================================
