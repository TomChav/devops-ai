# devops-ia

Plugin de Claude Code con prácticas de DevOps para equipos que desarrollan con agentes de IA: promoción QA → PROD, despliegue verificable, reversión, secretos, migraciones, ramas por tarea, transparencia del trabajo coordinado y guardas automáticas.

No trae datos de ninguna empresa, entorno ni herramienta concreta. Cada repositorio declara los suyos en un archivo `.devops-ia.json`.

## Instalación

```bash
claude plugin marketplace add TomChav/devops-ai
claude plugin install devops-ia@devops-ia
```

En cada repo donde se use, pide a Claude: *"configura devops-ia en este repo"*. Eso crea `.devops-ia.json` (ver `plantillas/devops-ia.example.json`).

Requisitos: `git`, `sh` y Python 3.8+ para los ganchos. Sin Python, los ganchos no bloquean nada.

## Cómo se activa

| Pieza | Se activa | Ejemplos |
|---|---|---|
| **Skills** | Solas, cuando lo que pides calza con su descripción; o con `/nombre` | "sube a QA", "pasa a producción", "revierte", "crea una migración", "toma la tarea 42", "da cuenta", "arma el showcase" |
| **Agentes** | La sesión les delega cuando la tarea calza, o los pides | "revisa el pipeline", "¿está listo para producción?", "revisa secretos" |
| **Ganchos** | El sistema los dispara ante un evento, siempre | antes de `git push`, antes de un comando que toca PROD, antes de escribir un archivo, al cerrar el turno |
| **Principios** | Los leen las skills y agentes cuando les toca | `principios/*.md` |

## Piezas

**Skills**

| Skill | Qué hace |
|---|---|
| `practicas-devops` | Índice de principios; responde "cuál es la buena práctica para…" |
| `configurar-repo` | Crea `.devops-ia.json` infiriendo lo que puede del repo |
| `desplegar-qa` | Commits ajenos → pruebas → bloqueo de QA → despliegue → verificación de salud → reporte |
| `promover-produccion` | Guardián → migraciones → despliegue con aprobación → verificación → reporte |
| `revertir` | Apagar si hay daño → ensayo → reversión → verificación → datos → reporte |
| `nueva-migracion` | Migración numerada, idempotente, con ensayo previo |
| `tarea-en-rama` | Rama + worktree por tarea; cierre y poda |
| `dar-cuenta` | Levanta la mano: registra hechos verificados y toma o libera bloqueos de recursos compartidos |
| `showcase` | Vista del trabajo coordinado de un período, contrastada con la evidencia real |
| `cerrar-tramo` | Deja el estado heredable (ESTADO, BOOTSTRAP, HISTORIA) y hace la prueba de herencia |
| `documentar-para-agentes` | CLAUDE.md/AGENTS.md como índice con topes y checklist de auditoría |
| `nuevo-mcp` | Servidor MCP gobernado: mínimo privilegio, solo lectura, auditoría |
| `lanzar-agente` | Comando para un agente en segundo plano con mínimo privilegio y prueba en seco |

**Agentes:** `guardian-promocion`, `auditor-pipeline`, `auditor-secretos`, `revisor-independiente`, `evaluador-llm`.

**Ganchos**

| Gancho | Momento | Efecto |
|---|---|---|
| `commits_ajenos` | Antes de `git push` | Pide confirmación si van commits de otro autor o si el push es forzado |
| `tocar_prod` | Antes de un comando de terminal | Pide confirmación si apunta a un marcador de PROD declarado |
| `secretos_en_repo` | Antes de escribir un archivo | Bloquea secretos en archivos versionables y `.env` no ignorados |
| `cierre` | Al cerrar el turno | Frena una vez si hubo despliegue sin verificar salud o efectos sin reportar |

Los ganchos fallan abiertos y se apagan con `DEVOPS_IA_HOOKS=0`, con un archivo `.devops-ia.off` en la raíz del repo o con `~/.devops-ia/hooks.off`.

**Transparencia.** `herramientas/dar_cuenta.py` mantiene una bitácora de solo anexar y los bloqueos de recursos compartidos en `~/.devops-ia/` (configurable con `DEVOPS_IA_DIR`). Todas las sesiones y agentes del equipo escriben ahí, y `showcase` lo convierte en una vista del trabajo coordinado.

**Plantillas:** CI (GitHub Actions, Azure Pipelines, GitLab CI), script de despliegue con reversión, verificación de salud, contrato de salud, migración, `CLAUDE.md` índice, `ESTADO.md`, `BOOTSTRAP.md`, `HISTORIA.md`, ADR, n8n como código, reglas de arquitectura y diseño de experimento LLM.

**Lecciones:** `lecciones/LECCIONES.md`, antipatrones observados con la regla que los evita.

## Principios

| Archivo | Tema |
|---|---|
| `principios/entornos-y-promocion.md` | E1–E8 |
| `principios/despliegue-y-reversion.md` | D1–D8 |
| `principios/secretos.md` | S1–S8 |
| `principios/base-de-datos.md` | B1–B9 |
| `principios/ramas-y-coordinacion.md` | R1–R9 |
| `principios/observabilidad-y-pruebas.md` | O1–O7, P1–P7 |
| `principios/ia-y-agentes.md` | A1–A11, L1–L10 |
| `principios/transparencia-y-rendicion.md` | T1–T10 |

## Mantener el plugin

```bash
python herramientas/verificar.py          # estructura + agnosticismo
python -m unittest discover -s tests      # ganchos y bitácora
```

El verificador falla si entra una ruta personal, un correo, una IP, un dominio real o un término vedado. Los términos vedados se pasan por la variable `TERMINOS_VEDADOS` (en CI, como secreto) o por un archivo local `.terminos-vedados.txt` que nunca se versiona.
