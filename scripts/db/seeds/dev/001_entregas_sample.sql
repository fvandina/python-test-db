-- ============================================
-- Script: 001_entregas_sample.sql
-- Descripción: Datos de prueba para desarrollo
-- Ambiente: DEV
-- ============================================

USE pedidos_db;

-- Limpiar datos existentes (solo en dev)
TRUNCATE TABLE entrgpdl;

-- Insertar entregas de prueba
INSERT INTO entrgpdl (
    pe_codped, epl_cartid, epl_nmprrt, epl_apprrt, 
    epl_compan, epl_direc1, epl_direc2, epl_ciuden, epl_proven, 
    epl_codpos, epl_cdpais, epl_telefc, epl_mail, 
    epl_tipdoc, epl_iddoc, epl_nomcom, epl_usrreg, epl_estado
) VALUES
-- Entrega 1: Pendiente
(
    12345, 'CART-2024-001', 'Juan', 'Pérez',
    'Acme Corp', 'Av. Principal 123', 'Piso 2, Oficina 201', 
    'Quito', 'Pichincha', '170150', 'EC',
    '+593991234567', 'juan.perez@example.com',
    'CED', '1712345678', 'JP Trading', 'admin', 'PENDIENTE'
),
-- Entrega 2: Procesando
(
    12346, 'CART-2024-002', 'María', 'González',
    'Tech Solutions', 'Calle Amazonas 456', '', 
    'Guayaquil', 'Guayas', '090150', 'EC',
    '+593987654321', 'maria.gonzalez@example.com',
    'CED', '0912345678', 'MG Imports', 'admin', 'PROCESANDO'
),
-- Entrega 3: Enviado
(
    12347, 'CART-2024-003', 'Carlos', 'Rodríguez',
    'Global Trading', 'Av. 6 de Diciembre 789', 'Edificio Platino', 
    'Quito', 'Pichincha', '170151', 'EC',
    '+593998765432', 'carlos.rodriguez@example.com',
    'PAS', 'EC123456', 'CR Logistics', 'admin', 'ENVIADO'
),
-- Entrega 4: Entregado
(
    12348, 'CART-2024-004', 'Ana', 'Martínez',
    '', 'Calle Larga 321', 'Casa Blanca', 
    'Cuenca', 'Azuay', '010150', 'EC',
    '+593991111111', 'ana.martinez@example.com',
    'CED', '0112345678', '', 'user01', 'ENTREGADO'
),
-- Entrega 5: Cancelado
(
    12349, 'CART-2024-005', 'Luis', 'Fernández',
    'Fernández e Hijos', 'Av. Colón 654', '', 
    'Quito', 'Pichincha', '170152', 'EC',
    '+593992222222', 'luis.fernandez@example.com',
    'RUC', '1790123456001', 'Ferretería LF', 'user02', 'CANCELADO'
),
-- Entrega 6: Pendiente (mismo pedido que #1, múltiples entregas)
(
    12345, 'CART-2024-006', 'Pedro', 'Sánchez',
    'Distribuidora PS', 'Av. Eloy Alfaro 987', 'Local 5', 
    'Quito', 'Pichincha', '170153', 'EC',
    '+593993333333', 'pedro.sanchez@example.com',
    'CED', '1713333333', 'PS Distribuciones', 'admin', 'PENDIENTE'
),
-- Entrega 7: Procesando
(
    12350, 'CART-2024-007', 'Laura', 'Torres',
    '', 'Calle España 147', 'Dpto 3B', 
    'Loja', 'Loja', '110150', 'EC',
    '+593994444444', 'laura.torres@example.com',
    'CED', '1114444444', '', 'user03', 'PROCESANDO'
),
-- Entrega 8: Enviado
(
    12351, 'CART-2024-008', 'Roberto', 'Vargas',
    'Vargas Comercial', 'Av. de las Américas 258', '', 
    'Guayaquil', 'Guayas', '090151', 'EC',
    '+593995555555', 'roberto.vargas@example.com',
    'RUC', '0992345678001', 'RV Trading', 'admin', 'ENVIADO'
),
-- Entrega 9: Pendiente
(
    12352, 'CART-2024-009', 'Sofía', 'Morales',
    'Tech Store', 'Calle García Moreno 369', 'Centro Comercial Plaza', 
    'Ambato', 'Tungurahua', '180150', 'EC',
    '+593996666666', 'sofia.morales@example.com',
    'CED', '1806666666', 'SM Electronics', 'user04', 'PENDIENTE'
),
-- Entrega 10: Procesando
(
    12353, 'CART-2024-010', 'Diego', 'Jiménez',
    '', 'Av. Interoceánica 741', 'Conjunto Residencial Los Pinos', 
    'Quito', 'Pichincha', '170154', 'EC',
    '+593997777777', 'diego.jimenez@example.com',
    'CED', '1717777777', '', 'admin', 'PROCESANDO'
);

-- Verificar inserción
SELECT 
    'Datos insertados exitosamente' AS resultado,
    COUNT(*) AS total_entregas,
    COUNT(DISTINCT pe_codped) AS total_pedidos,
    COUNT(DISTINCT epl_estado) AS total_estados
FROM entrgpdl;

-- Resumen por estado
SELECT 
    epl_estado AS estado,
    COUNT(*) AS cantidad
FROM entrgpdl
GROUP BY epl_estado
ORDER BY cantidad DESC;
