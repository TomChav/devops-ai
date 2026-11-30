# Base de datos

## B1. Migraciones numeradas e inmutables
**Cada cambio de esquema es un guion numerado (`0001_descripcion.sql`). Un guion ya aplicado en cualquier entorno compartido no se edita: se corrige con uno nuevo.**
Por qué: todos los entornos convergen al mismo esquema siguiendo la misma secuencia.
Señal: el diff de un guion antiguo cambia en un PR.

## B2. Idempotentes y en orden
**Cada guion se puede correr dos veces sin daño (comprueba existencia antes de crear) y se niega a correr si falta el anterior. Corre en su propia transacción y se registra en una tabla de versión.**
Por qué: reintentos seguros y estado del esquema consultable.

## B3. Mostrar antes de aplicar
**El aplicador tiene un modo que lista qué guiones correría sin ejecutarlos.**
Por qué: el ensayo es gratis; el error en PROD no.

## B4. Secuencia de paquete
**Detectar deriva → respaldar → aplicar → verificar → prueba de humo. Los cambios aditivos tienen un guion de reversión preparado.**
Por qué: el respaldo y la reversión existen antes de necesitarlos.

## B5. Las migraciones van en el pipeline
**Se aplican como etapa del pipeline, con el mismo control de promoción que el código.**
Por qué: una migración manual es un despliegue sin rastro.
Señal: "las migraciones las corre alguien a mano antes del deploy".

## B6. Leer en PROD es una decisión explícita
**El acceso de lectura a PROD exige declararlo (variable o parámetro), usa una cuenta de solo lectura y una conexión que no expone `commit`. Una guardia valida que el destino sea el esperado.**
Por qué: la lectura accidental sobre la base equivocada es el primer paso de la escritura accidental.

## B7. Consultas de diagnóstico no bloquean
**Las consultas ad hoc contra entornos compartidos usan intención de solo lectura, aislamiento que no toma bloqueos y tope de filas y tiempo.**

## B8. Limpiar QA = borrar con respaldo
**Antes de borrar datos de QA se exportan (con huella sha256), se ensaya en una transacción revertida y se filtra explícitamente por entorno.**
Por qué: QA también tiene datos que alguien está usando para probar.

## B9. Separar entornos en la base, no en una columna
**QA y PROD no comparten base de datos ni esquema; una columna `entorno` no es aislamiento.**
