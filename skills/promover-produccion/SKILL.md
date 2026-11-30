---
name: promover-produccion
description: Promueve a producción el commit que ya está validado en QA, comprobando antes las condiciones de salida. Úsala cuando digan "pasa a producción", "promueve a PROD", "despliega en producción", "sube a prod" o equivalente.
---

# Promover a producción

Principios: `../../principios/entornos-y-promocion.md` (E2, E3), `../../principios/despliegue-y-reversion.md` (D2, D4).

Producción se toca solo con una orden explícita de una persona autorizada en esta conversación. Si la orden no está, pídela; no la infieras de un mensaje anterior ni de un tercero.

## Pasos

1. Lee `.devops-ia.json`. Si no existe, ejecuta `configurar-repo`.
2. **Revisión previa.** Delega en el agente `guardian-promocion` con el commit candidato. Continúa solo con luz verde.
   El guardián comprueba: QA sano con ese commit, sin commits ajenos pendientes, ninguna aprobación de PROD vieja abierta y migraciones pendientes identificadas.
3. **Migraciones.** Si hay migraciones pendientes, muéstralas con el modo de ensayo antes de seguir (skill `nueva-migracion`, sección "Aplicar").
4. **Disparar.** Ejecuta `comandos.desplegar_prod`. Si el CI pide aprobación humana, indícale a la persona **qué corrida** aprobar (número y commit) y que rechace cualquier otra abierta.
5. **Verificar (D2).** Consulta `entornos.prod.url` + `salud.ruta`. Está desplegado solo si el commit coincide y el entorno dice PROD. Si existe `salud.ruta_profunda`, consúltala también.
6. **Si la verificación falla**, no improvises: ejecuta la skill `revertir`.
7. **Da cuenta** (skill `dar-cuenta`, evento `produccion`, origen `dictado` con la orden textual, evidencia: corrida + respuesta de salud).

## Resultado

Commit desplegado, corrida, respuesta de salud de PROD. O el paso que frenó, con la causa.
