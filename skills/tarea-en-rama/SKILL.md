---
name: tarea-en-rama
description: Abre o cierra el espacio de trabajo aislado de una tarea (rama + git worktree propio) y poda los worktrees que quedaron huérfanos. Úsala cuando digan "toma la tarea N", "empieza el ticket N", "abre una rama para…", "cierra la tarea", "limpia los worktrees" o al trabajar en paralelo con otras sesiones o agentes.
---

# Tarea en rama

Principios: `../../principios/ramas-y-coordinacion.md` (R1–R4).

## Abrir

1. Desde la carpeta principal, actualiza: `git fetch <remoto>`.
2. Nombre de rama: `<tipo>/<id>-<descripcion-corta>` (tipo: `feat`, `fix`, `chore`, `docs`).
3. Crea el worktree como carpeta hermana: `git worktree add ../<repo>-<id> -b <rama> <remoto>/<rama_principal>`.
4. Trabaja solo dentro de esa carpeta. La carpeta principal no cambia de rama.
5. Da cuenta (skill `dar-cuenta`, evento `tomada`, evidencia: rama creada).

## Cerrar

1. Confirma que la rama está integrada (`git branch -r --merged <remoto>/<rama_principal>`) o que se descarta por decisión explícita.
2. Verifica que el worktree no tenga cambios sin commitear. Si los tiene, revisa la autoría antes de descartar nada (R4).
3. `git worktree remove ../<repo>-<id>` y `git branch -d <rama>`.
4. Si la tarea se integró, da cuenta (skill `dar-cuenta`, evento `resuelta`, evidencia: commit o PR integrado).

## Podar

1. `git worktree list` y `git worktree prune --dry-run`.
2. Lista los worktrees cuya rama ya está integrada o cuya carpeta no existe. Propón eliminarlos; no borres los que tienen cambios sin commitear.

## Resultado

Ruta del worktree y rama (al abrir), o qué se eliminó y qué quedó (al cerrar o podar).
