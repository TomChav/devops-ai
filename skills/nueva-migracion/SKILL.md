---
name: nueva-migracion
description: Crea o aplica una migración de base de datos numerada, idempotente y con ensayo previo. Úsala cuando pidan agregar o cambiar una tabla, columna, índice o vista, "cambia el esquema", "crea una migración", o "aplica las migraciones pendientes".
---

# Migraciones

Principios: `../../principios/base-de-datos.md` (B1–B5).

## Crear

1. Lee `migraciones.carpeta` y `migraciones.patron` de `.devops-ia.json`. Si el repo usa una herramienta de migraciones (Flyway, Liquibase, Alembic, EF, Prisma, Rails, etc.), usa la suya y su convención; las reglas siguen valiendo.
2. Toma el siguiente número libre. **No edites un guion existente** que ya pueda estar aplicado en un entorno compartido (B1): corrige con uno nuevo.
3. Escribe el guion a partir de `../../plantillas/migraciones/0001_ejemplo.sql`:
   - Comprueba existencia antes de crear o alterar (idempotente).
   - Verifica que la migración anterior esté registrada; si no, aborta.
   - Una transacción por guion; registra la versión al final.
4. Si el cambio no es aditivo (borra, renombra, cambia tipo), escribe también su guion de reversión y avisa que requiere respaldo previo.

## Aplicar

1. Ensayo: corre `migraciones.mostrar` (o el modo de ensayo de la herramienta) y muestra qué guiones se aplicarían.
2. Si el destino es un entorno compartido, sigue la secuencia: detectar deriva → respaldar → aplicar → verificar → prueba de humo (B4).
3. Preferir que el pipeline aplique la migración (B5). Aplicar a mano solo en local o con autorización explícita.

## Resultado

Guion(es) creados o aplicados, salida del ensayo y estado de la tabla de versión.
