# Entornos y promoción

Cada regla: **qué** · por qué · señal de que se está incumpliendo.

## E1. Un solo camino de promoción
**QA se despliega solo al integrar en la rama principal; PROD se despliega a pedido, desde el mismo artefacto que pasó por QA.**
Por qué: lo que llega a PROD es exactamente lo que se probó; no se reconstruye en el camino.
Señal: PROD se construye aparte, desde otra rama o desde el PC de alguien.

## E2. PROD exige tres condiciones a la vez
**Pedido explícito (parámetro o acción manual) + aprobación humana en el entorno + QA sano en la misma corrida.**
Por qué: ninguna de las tres basta sola; juntas evitan despliegues accidentales y despliegues de algo roto.
Señal: un push basta para llegar a PROD, o la aprobación existe pero QA no se verificó.

## E3. Las aprobaciones vencen
**Una aprobación pendiente se aprueba solo si corresponde al último commit validado. Las viejas se rechazan o expiran. El entorno de PROD admite una sola corrida a la vez (bloqueo exclusivo).**
Por qué: aprobar una corrida antigua redespliega código anterior sin que nadie lo note.
Señal: hay varias aprobaciones de PROD abiertas al mismo tiempo; una corrida "exitosa" no se contrasta con el commit desplegado.

## E4. Un script, N entornos
**La lógica de despliegue es una sola; los entornos difieren solo en parámetros y archivos de valores.**
Por qué: lo que funciona en QA funciona en PROD porque es el mismo código de despliegue.
Señal: existen `deploy-qa.sh` y `deploy-prod.sh` con lógica distinta.

## E5. Cada entorno se declara y se comprueba
**El servicio sabe en qué entorno corre (variable explícita) y lo publica en su endpoint de salud. El despliegue aborta si la configuración no coincide con el entorno destino.**
Por qué: evita la clase de error "la configuración de QA quedó en PROD".
Señal: nadie puede responder en un segundo "¿qué commit y qué entorno está corriendo ahí?".

## E6. Las acciones operativas también son código
**Apagar, revertir, sembrar datos de prueba o reiniciar se ejecutan como acciones parametrizadas del pipeline, no desde un equipo personal. Dos acciones incompatibles en la misma corrida se rechazan.**
Por qué: quedan auditadas, son repetibles y no dependen de quién está conectado.
Señal: el procedimiento de emergencia empieza con "conéctate al servidor".

## E7. Documentación no despliega
**Los cambios que solo tocan documentación quedan excluidos del disparador del pipeline (filtro por rutas). No se usan marcas tipo `[skip ci]` que afectan a todo el push.**
Por qué: cada despliegue innecesario abre una aprobación y ensucia el historial.
Señal: hay corridas de despliegue cuyo único cambio es un `.md`.

## E8. Ante la duda, apagar
**El runbook de emergencia prioriza detener el daño (interruptor de apagado o modo solo lectura) antes de diagnosticar. Se traza antes de tocar.**
Por qué: un servicio apagado se explica; datos corruptos no.
Señal: no existe un interruptor de apagado o solo lectura probado.
