---
name: cerrar-tramo
description: Cierra un tramo de trabajo dejando el estado del proyecto heredable por otra sesión o agente sin historial (ESTADO.md reescrito, BOOTSTRAP.md, histórico desalojado y prueba de herencia). Úsala cuando digan "cierra la sesión", "deja esto heredable", "actualiza el estado", "prepárate para perder el contexto" o al terminar un bloque de trabajo.
---

# Cerrar un tramo

Principios: `../../principios/ia-y-agentes.md` (A9, A10), `../../principios/transparencia-y-rendicion.md` (T1, T2).
Plantillas: `../../plantillas/docs/ESTADO.md`, `../../plantillas/docs/BOOTSTRAP.md`.

## Pasos

1. **Verifica antes de escribir.** Cada afirmación del estado se contrasta con git (`git log`, ramas, worktrees), el disco y los entornos (`/health`). Lo que no se pueda verificar se marca `(inferido)`.
2. **Reescribe `ESTADO.md` entero** (tope 6k caracteres): hecho con evidencia, en curso, bloqueado y quién destraba, decisiones pendientes y de quién, siguiente paso, commit por entorno. Nunca agregues al final.
3. **Desaloja** lo que ya no sirve para decidir a `HISTORIA.md` (no se carga por defecto).
4. **Actualiza `BOOTSTRAP.md`** solo si cambió cómo se retoma (tope 2,5k): qué verificar y qué leer, en ese orden.
5. **En el repo de código** solo queda una sección "Al iniciar" de tres líneas que apunta a ESTADO y BOOTSTRAP.
6. **Da cuenta** de lo cerrado en el tramo (skill `dar-cuenta`).
7. **Prueba de herencia:** lanza un subagente nuevo sin historial con la instrucción "retoma este proyecto" y solo acceso a BOOTSTRAP. Compara lo que entendió con el estado real. Si se equivoca, corrige el documento, no la respuesta.

## Resultado

Ruta de los archivos actualizados, resultado de la prueba de herencia y el siguiente paso.
