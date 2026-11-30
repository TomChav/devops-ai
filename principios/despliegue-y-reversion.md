# Despliegue y reversión

## D1. El artefacto lleva su commit
**La imagen o paquete se etiqueta con el commit (no con `latest`) y lo lleva dentro (variable de construcción o etiqueta OCI `org.opencontainers.image.revision`).**
Por qué: permite verificar qué se desplegó y revertir a una versión exacta.
Señal: el servicio responde `commit: desconocido` o la etiqueta es `latest`.

## D2. Desplegar = reemplazar + verificar
**Un despliegue termina cuando el endpoint de salud del entorno responde con el commit esperado, no cuando el comando termina sin error.**
Por qué: "el pipeline salió verde" no prueba que el servicio nuevo esté corriendo.
Señal: el pipeline no consulta la salud después de desplegar.

## D3. Respaldo antes de tocar
**Antes de reemplazar, se guarda la configuración y la versión vigente (`.anterior`).**
Por qué: la reversión no depende de reconstruir nada.
Señal: revertir requiere buscar "cuál era la versión de antes".

## D4. Reversión automática y verificada
**Si la verificación falla tras N intentos, se restaura versión y configuración anteriores, y la reversión también se verifica. Si era el primer despliegue, se baja el servicio.**
Por qué: una reversión no verificada puede dejar el entorno peor que el fallo original.
Señal: la reversión es manual o no se comprueba.

## D5. Todo comando externo con tiempo límite
**Cada llamada a contenedores, red o registros lleva `timeout`.**
Por qué: una corrida colgada bloquea el entorno y las siguientes promociones.
Señal: corridas que quedan "en curso" por horas.

## D6. Limpieza conservadora
**Al limpiar imágenes o artefactos se conservan las que usa cualquier servicio y las últimas N versiones.**
Por qué: la reversión necesita la versión anterior disponible.

## D7. Cambios de datos: ensayo → ejecutar → verificar
**Toda corrección de datos en un entorno compartido se ensaya primero (transacción revertida o modo `--solo-mostrar`), luego se ejecuta en una transacción, luego se verifica con una consulta independiente. Se certifica en QA antes de PROD y queda evidencia.**
Por qué: separa "qué haría" de "qué hizo" y deja rastro auditable.
Señal: un `UPDATE` corrido a mano sin ensayo ni evidencia.

## D8. Comprobar conectividad antes de construir
**El primer paso del pipeline verifica que el agente alcanza registros y dependencias.**
Por qué: falla rápido y con un mensaje claro en vez de a mitad de la construcción.
