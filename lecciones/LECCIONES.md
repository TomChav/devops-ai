# Lecciones

Antipatrones observados en equipos que desarrollan con agentes, con la regla que los evita.

| Qué pasó | Consecuencia | Regla |
|---|---|---|
| Se aprobó una corrida de PROD pendiente de días atrás | Se redesplegó código anterior sin que nadie lo notara | E3 |
| Un push arrastró commits de otra sesión | Llegó a QA trabajo que su autor no había validado | R3 |
| Una sesión revirtió cambios sin commitear creyéndolos propios | Se perdió trabajo de otra sesión | R4 |
| Alguien construyó la imagen a mano en el servidor | La salud respondía "commit desconocido"; se perdió la trazabilidad | D1 |
| El pipeline salió verde pero un proceso trabajador estaba caído | Se dio por desplegado un servicio incompleto | O3 |
| La única bitácora de escrituras era el log del contenedor | Al recrearlo se perdió el rastro | O5 |
| QA y PROD compartían base, separados por una columna | Una consulta sin filtro mezcló entornos | B9 |
| Las migraciones se aplicaban a mano antes del despliegue | Entornos con esquemas distintos sin registro | B5 |
| Se reanudó el mismo subagente pasada tras pasada | Su contexto creció sin control y el costo se disparó | A2 |
| Varios agentes releían toda la documentación por un defecto simple | Mucho tiempo para un cambio de una línea | A3 |
| El conjunto de referencia (golden) vivía fuera de git | Al re-sellarlo se perdió la línea base | L3 |
| Se evaluó un prompt con una sola corrida por caso | No se podía distinguir mejora de ruido | L3 |
| Datos personales reales llegaron a pruebas y a la API de un modelo | Exposición de datos y clave a rotar | P7, S8 |
| Archivos de utilidades copiados a mano entre servidores MCP | Versiones divergentes del mismo código | L10 |
| Worktrees de tareas cerradas quedaron vivos | Ramas viejas confundían a los agentes | R2 |
| Hubo commits y despliegues sin reporte | El avance se reconstruyó leyendo git; choques entre sesiones | T6 |
