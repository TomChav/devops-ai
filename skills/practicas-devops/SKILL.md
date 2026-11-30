---
name: practicas-devops
description: Índice de prácticas de DevOps para desarrollo con agentes de IA. Úsala cuando se diseñe o revise un pipeline de CI/CD, la separación de entornos QA/PROD, el manejo de secretos, migraciones de base de datos, la estrategia de ramas, el endpoint de salud, la suite de pruebas, la coordinación entre agentes o la integración de un LLM en producción, o cuando pregunten "cuál es la buena práctica para…".
---

# Prácticas DevOps

Esta skill es el índice. Lee **solo** el archivo del tema que toca; no cargues todos.

| Tema | Archivo |
|---|---|
| Promoción QA → PROD, aprobaciones, acciones operativas, emergencias | `../../principios/entornos-y-promocion.md` |
| Artefacto con commit, verificación, reversión, cambios de datos | `../../principios/despliegue-y-reversion.md` |
| Secretos, `.env`, credenciales de servicio | `../../principios/secretos.md` |
| Migraciones, lectura en PROD, limpieza de QA | `../../principios/base-de-datos.md` |
| Ramas, worktrees, push, bloqueos entre sesiones | `../../principios/ramas-y-coordinacion.md` |
| Endpoint de salud, registros, suite de pruebas | `../../principios/observabilidad-y-pruebas.md` |
| Trabajo con agentes, LLM en producción, MCP | `../../principios/ia-y-agentes.md` |
| Transparencia, reportes, showcase | `../../principios/transparencia-y-rendicion.md` |
| Antipatrones observados | `../../lecciones/LECCIONES.md` |

Plantillas reutilizables en `../../plantillas/` (CI, despliegue, salud, migraciones, documentación, n8n, reglas de arquitectura, experimento LLM).

## Cómo responder

1. Cita la regla por su código (por ejemplo `E3`) y su "por qué" en una línea.
2. Si el repo tiene `.devops-ia.json`, aterriza la respuesta con sus valores (entornos, ruta de salud, comandos).
3. Si una práctica no aplica al stack del repo, dilo y propón el equivalente; no fuerces la herramienta del ejemplo.
