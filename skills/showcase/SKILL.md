---
name: showcase
description: Arma la vista del trabajo coordinado de un período (qué llegó a producción, qué está en QA, qué se resolvió, bloqueos y decisiones pendientes) a partir de la bitácora y la evidencia de git, CI y salud, para mostrarlo a quien decide. Úsala cuando digan "muestra lo hecho", "arma el showcase", "resumen de la semana", "qué avanzamos", "prepara la demo" o "cuánto cumplimos el reporte".
---

# Showcase del trabajo coordinado

Principios: `../../principios/transparencia-y-rendicion.md` (T7–T9).

Herramienta: `python ../../herramientas/dar_cuenta.py` (ruta relativa a esta skill).

## Pasos

1. Define el período (por defecto, últimos 7 días) y si es de un proyecto o de todos.
2. Genera la base: `python <ruta>/dar_cuenta.py showcase --desde 7d [--proyecto <nombre>]`.
3. **Contrasta con la evidencia real** (la traza manda): para cada hecho en QA o producción, confirma que el endpoint de salud del entorno responde con ese commit. Marca lo que no coincida; no lo ocultes.
4. **Completa lo no reportado**: compara con `git log --since` de los repos involucrados. Lo que tiene commits pero no reporte va en una sección "Sin reporte" (es un hallazgo de transparencia, no un error a esconder).
5. Ordena por impacto: producción → QA → resuelto → decisiones pendientes → bloqueos → en curso. Lo cerrado se muestra (T8).
6. Agrega el cumplimiento: `python <ruta>/dar_cuenta.py cumplimiento --desde 7d`.

## Formato

- Primera línea: el resultado más importante del período, en lenguaje de negocio.
- Cada ítem: qué cambió para quien lo usa · enlace o identificador de la evidencia (commit, PR, corrida) · entorno.
- Decisiones pendientes con su dueño y la recomendación primero.
- Sin jerga interna, sin rutas locales, sin datos personales ni secretos.

Si piden una página para compartir, construye una a partir de este contenido; el Markdown es la fuente.
