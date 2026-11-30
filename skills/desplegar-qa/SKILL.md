---
name: desplegar-qa
description: Lleva el commit actual al entorno de QA y confirma que quedó corriendo. Úsala cuando digan "sube a QA", "despliega en QA", "llévalo a QA", "prueba esto en QA" o equivalente.
---

# Desplegar a QA

Principios: `../../principios/entornos-y-promocion.md` (E1, E5), `../../principios/despliegue-y-reversion.md` (D2), `../../principios/ramas-y-coordinacion.md` (R3, R5).

## Pasos

1. Lee `.devops-ia.json`. Si no existe, ejecuta la skill `configurar-repo` primero.
2. **Commits ajenos (R3).** Lista `git log <remoto>/<rama_principal>..HEAD --format='%h %ae %s'`. Si hay commits de otro autor, detente y pregunta qué hacer con ellos.
3. **Pruebas.** Corre `comandos.pruebas` sobre el commit exacto que se va a desplegar. Si fallan, detente.
4. **Entorno libre (R5).** Toma el bloqueo `qa:<app>` con la skill `dar-cuenta`. Código 3 = ocupado: no despliegues.
5. **Disparar.** Ejecuta `comandos.desplegar_qa`. Anota el commit (`git rev-parse --short HEAD`).
6. **Esperar la corrida.** Si el CI tiene CLI (`gh run watch`, `az pipelines runs show`, `glab ci status`), sigue la corrida de ese commit hasta que termine. Usa esperas acotadas, no un bucle sin tope.
7. **Verificar (D2).** Consulta `entornos.qa.url` + `salud.ruta`. QA está desplegado solo si `salud.campo_commit` coincide con el commit anotado y `salud.campo_entorno` dice QA.
8. Libera el bloqueo de QA con la evidencia de salud y **da cuenta** (skill `dar-cuenta`, evento `qa`, evidencia: commit + respuesta de salud).

## Resultado

Una línea: commit, corrida, respuesta de salud. Si algo falló: en qué paso, la causa y la acción siguiente.
