# Observabilidad y pruebas

## Salud

### O1. Dos niveles de salud
**`/health` (liviano, sin autenticación, sin tocar dependencias) responde commit, origen del commit, entorno e interruptores activos. `/health/deep` comprueba base, almacenamiento y dependencias y responde 503 si alguna falla.**
Por qué: el pipeline necesita una respuesta rápida; la operación necesita la profunda.
Ver `plantillas/salud/CONTRATO.md`.

### O2. La salud es un contrato
**El formato de `/health` es estable, compacto y nunca incluye secretos ni datos personales.** El pipeline depende de él.

### O3. Verificar todos los procesos
**Si el servicio tiene varios procesos (web, trabajadores, colas), la verificación del despliegue los cubre a todos.**
Señal: un trabajador caído no detiene el pipeline.

### O4. Interruptores visibles
**Las banderas de funcionalidad y los interruptores de apagado viven en la configuración del entorno, nacen apagados y se publican en `/health`.**

### O5. Registros fuera del contenedor
**Los registros van a un destino que sobrevive al contenedor. Una escritura en sistemas externos deja una línea estructurada (JSON) con quién, qué y cuándo.**
Señal: la única bitácora es el log del contenedor, que se pierde al recrearlo.

### O6. Horas locales con desfase
**Toda hora que lee una persona se muestra en hora local con desfase explícito (`-03:00`). Los datos se guardan en UTC o con desfase.**

### O7. La traza manda sobre el repositorio
**Para afirmar qué está corriendo se consulta la traza real (`/health`, logs, versión desplegada), no el código del repo. Si divergen, la divergencia es el hallazgo.**

## Pruebas

### P1. Suite hermética
**Las pruebas no necesitan base real, red ni `.env`. Usan datos sintéticos.**
Por qué: corren igual en cualquier equipo y en CI, y no filtran datos.

### P2. En paralelo por defecto
**La suite corre en paralelo (por ejemplo `pytest -n auto`, `jest --maxWorkers`).**

### P3. Liviana por defecto, completa antes de PROD
**El pipeline corre la suite liviana en cada integración; la completa corre antes de promover a PROD.**

### P4. Pruebas candado de arquitectura
**Pruebas que fallan si se rompe una invariante: quién puede escribir hacia afuera, qué módulo no depende de cuál, filtros obligatorios por entorno. Mejor si las reglas están en un archivo legible por máquina.**

### P5. Saltar pruebas es una excepción visible
**Si existe un parámetro para saltar pruebas, la corrida queda marcada y la suite se corre localmente sobre el commit exacto antes de promover.**

### P6. Pruebas acotadas al cambio
**Cada cambio trae las pruebas que lo validan, no una suite nueva por iniciativa propia. Una suite amplia se propone antes de construirse.**

### P7. Nada de datos reales en pruebas
**Ningún documento, identificador o dato personal real entra a pruebas, fixtures ni al repo.**
