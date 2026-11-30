-- 0001_ejemplo.sql
-- Propósito: <una línea>. Aditivo: sí | no (si no, adjuntar 0001_ejemplo.revertir.sql y respaldar antes).
-- Reglas (B1-B3): no editar una vez aplicado en un entorno compartido; idempotente; una transacción;
-- exige la versión anterior; registra su versión al final.
-- Sintaxis de ejemplo en SQL estándar; adaptar al motor (Postgres, SQL Server, MySQL…).

BEGIN;

-- Tabla de versión (la crea la primera migración; idempotente).
CREATE TABLE IF NOT EXISTS version_esquema (
    version     INTEGER PRIMARY KEY,
    nombre      VARCHAR(200) NOT NULL,
    aplicada_en TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Exigir la anterior (desde la 0002 en adelante):
-- DO $$ BEGIN
--   IF NOT EXISTS (SELECT 1 FROM version_esquema WHERE version = 1) THEN
--     RAISE EXCEPTION 'Falta la migración 0001';
--   END IF;
-- END $$;

-- Cambio idempotente.
CREATE TABLE IF NOT EXISTS ejemplo (
    id         INTEGER PRIMARY KEY,
    nombre     VARCHAR(100) NOT NULL,
    creado_en  TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Registrar la versión (idempotente).
INSERT INTO version_esquema (version, nombre)
SELECT 1, '0001_ejemplo'
WHERE NOT EXISTS (SELECT 1 FROM version_esquema WHERE version = 1);

COMMIT;
