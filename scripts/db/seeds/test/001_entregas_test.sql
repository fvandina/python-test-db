-- ============================================
-- Script: 001_entregas_test.sql
-- Descripción: Datos mínimos para testing
-- Ambiente: TEST
-- ============================================

USE pedidos_db;

-- Limpiar datos existentes
TRUNCATE TABLE entrgpdl;

-- Insertar solo 3 entregas mínimas para tests
INSERT INTO entrgpdl (
    pe_codped, epl_cartid, epl_nmprrt, epl_apprrt, 
    epl_compan, epl_direc1, epl_direc2, epl_ciuden, epl_proven, 
    epl_codpos, epl_cdpais, epl_telefc, epl_mail, 
    epl_tipdoc, epl_iddoc, epl_nomcom, epl_usrreg, epl_estado
) VALUES
-- Entrega de prueba 1: Básica
(
    1, 'TEST-CART-001', 'Test', 'User',
    'Test Company', 'Test Street 123', '', 
    'Quito', 'Pichincha', '170150', 'EC',
    '+593999999999', 'test@example.com',
    'CED', '1234567890', 'Test Trading', 'test_user', 'PENDIENTE'
),
-- Entrega de prueba 2: Para validar estados
(
    2, 'TEST-CART-002', 'Test2', 'User2',
    '', 'Test Avenue 456', '', 
    'Guayaquil', 'Guayas', '090150', 'EC',
    '+593988888888', 'test2@example.com',
    'CED', '0987654321', '', 'test_user', 'PROCESANDO'
),
-- Entrega de prueba 3: Para testing de eliminación
(
    3, 'TEST-CART-003', 'Test3', 'User3',
    'Test Corp', 'Test Road 789', 'Floor 1', 
    'Cuenca', 'Azuay', '010150', 'EC',
    '+593977777777', 'test3@example.com',
    'PAS', 'EC999999', 'Test Inc', 'test_user', 'ENVIADO'
);

-- Verificar
SELECT 
    'Datos de test insertados' AS resultado,
    COUNT(*) AS total
FROM entrgpdl;
