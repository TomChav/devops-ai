# Retomar <proyecto>

> Protocolo de reentrada para una sesión o agente sin historial. Guarda la ruta al estado, no el estado. Tope: 2,5k caracteres.

1. **Verifica primero:** `git -C <repo> fetch && git -C <repo> status`, `<comando de pruebas>`, `<url-qa>/health`.
2. **Lee el estado:** `<ruta>/ESTADO.md`. Si contradice a `git log`, manda `git log`.
3. **Lee el índice del repo:** `<repo>/CLAUDE.md`.
4. **Antes de actuar** sobre un recurso compartido, toma su bloqueo (skill `dar-cuenta`).
5. **Lo que no está en el estado** no se da por hecho: pregúntalo o verifícalo.
