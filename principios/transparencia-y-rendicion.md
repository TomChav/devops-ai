# Transparencia y rendición de cuentas

El trabajo coordinado entre personas, sesiones y agentes solo funciona si cada uno levanta la mano cuando pasa algo, con evidencia, y si ese registro se puede mostrar.

## T1. Levantar la mano en el momento
**Cada hecho relevante se reporta cuando ocurre, no al final del día: tarea tomada, resuelta, nueva, bloqueo, decisión, paso a QA, paso a PROD.**
Por qué: un bloqueo avisado a tiempo se resuelve; uno descubierto al cierre ya costó el día.
Señal: el avance se reconstruye leyendo el historial de git porque nadie lo reportó.

## T2. Solo hechos verificados, con evidencia
**Se reporta lo que tiene evidencia: commit, corrida del pipeline, respuesta de salud, resultado de una prueba o palabra textual de quien decide. Lo que está en discusión no se reporta como hecho.**
Por qué: el registro sirve para decidir; una conjetura registrada como hecho contamina las decisiones.

## T3. Origen declarado
**Cada reporte dice si el hecho fue dictado (lo dijo una persona con autoridad) o inferido (lo dedujo el agente).**
Por qué: permite auditar qué decisiones tomó una persona y cuáles un agente.

## T4. Formato corto y fijo
**Hecho · decisión pendiente (de quién) · siguiente paso.** Tres líneas como máximo.
Por qué: un reporte que se lee en diez segundos se lee siempre.

## T5. Registro de solo anexar, un escritor del tablero
**Los reportes van a una bitácora de solo anexar (JSONL), con escritura atómica. Si existe un tablero o archivo de estado compartido, lo escribe un único responsable a partir de la bitácora.**
Por qué: nadie reescribe la historia y no hay escrituras concurrentes.

## T6. Ningún efecto sin reporte
**Un turno de trabajo que hizo commit, push, despliegue o escritura en un sistema compartido no se cierra sin su reporte.** Un gancho de cierre lo hace cumplir.
Por qué: los efectos silenciosos son la causa principal de choques entre sesiones.

## T7. Mostrar, no narrar (showcase)
**El trabajo se muestra con evidencia navegable: qué cambió, enlace al commit o PR, corrida, entorno y su respuesta de salud, antes/después. Los resultados se ordenan por impacto, no por orden cronológico.**
Por qué: lo que no se ve no existe para quien decide, y la evidencia evita discusiones sobre si algo "está listo".

## T8. Lo cerrado se sigue viendo
**El resumen de un período incluye lo cerrado, no solo lo pendiente.**
Por qué: el avance visible sostiene la confianza y la prioridad del trabajo.

## T9. Cumplimiento medible
**Se puede medir por sesión o agente: efectos realizados, reportes hechos, reportes devueltos por falta de evidencia, cierres frenados.**
Por qué: la transparencia que no se mide se degrada.

## T10. Los bloqueos y decisiones van a quien decide
**Un bloqueo nombra quién lo puede destrabar. Una decisión pendiente nombra a quien le corresponde y se pregunta en lenguaje de negocio, con la recomendación primero.**
