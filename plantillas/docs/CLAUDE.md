# <nombre-del-repo>

<Qué es, en una línea. Qué NO es, en una línea.>

## Al iniciar

1. Estado vigente: `<ruta a ESTADO.md fuera de las ramas>` — si contradice a `git log`, manda `git log`.
2. Verifica antes de leer: `git status`, `<comando de pruebas>`, `<url>/health`.

## Si te piden… lee…

| Si te piden | Lee | Corre |
|---|---|---|
| <tarea frecuente 1> | `<ruta/CLAUDE.md>` | `<comando>` |
| <tarea frecuente 2> | `<ruta>` | `<comando>` |
| Desplegar | skill `desplegar-qa` / `promover-produccion` | — |

## Invariantes

- <regla que nunca se rompe, con su porqué en media línea>
- <…>

## Reglas de este archivo

- Es un índice, no un resumen: cada hecho tiene un solo hogar y se ancla como `Archivo › Símbolo`.
- Sin fechas, hashes ni conteos que envejecen: pon el comando que los mide.
- Lo no verificado se marca `(inferido)`.
- Tope: 15k caracteres. Si no cabe, se parte en un CLAUDE.md por módulo.
