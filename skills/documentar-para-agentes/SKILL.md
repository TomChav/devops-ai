---
name: documentar-para-agentes
description: Levanta, mantiene o audita los archivos de contexto para agentes de un repositorio (CLAUDE.md, AGENTS.md) como índice de navegación con topes de tamaño y anclas verificables. Úsala cuando pidan documentar un repo para agentes, crear o mejorar el CLAUDE.md, o auditar si la documentación para agentes está al día.
---

# Documentación para agentes

Principio: `../../principios/ia-y-agentes.md` (A9). Plantilla: `../../plantillas/docs/CLAUDE.md`.

## Estructura

- **Raíz:** índice "si te piden X, lee Y, corre Z", invariantes y "Al iniciar". Tope 15k caracteres.
- **Un nodo por unidad de compilación o capacidad** (cada carpeta con su propio `package.json`, `pyproject.toml`, `*.csproj`, `go.mod`…). Tope 10k.
- **Nodos de flujo** para procesos que cruzan módulos. Tope 6k.
- **Lápidas** para lo retirado: qué era, por qué se retiró, qué lo reemplaza. Tope 2k.
- `AGENTS.md` apunta a la misma fuente; no duplica contenido.

## Reglas de contenido

- Cada hecho tiene un solo hogar; los demás nodos enlazan.
- Anclas como `Archivo › Símbolo`, no números de línea.
- Sin fechas, hashes, conteos ni versiones que envejecen: pon el comando que los mide.
- Sin secretos ni datos personales.
- Lo no verificado se marca `(inferido)`.
- Si un nodo no cabe en su tope, se parte; el tope no se sube.

## Auditoría (checklist)

1. Cada carpeta con archivo de compilación tiene su nodo.
2. Ningún nodo supera su tope.
3. Toda ruta citada entre comillas invertidas existe.
4. No hay fechas, hashes ni conteos.
5. La raíz enruta a cada nodo.

Para levantar un repo grande, delega un subagente nuevo por nodo, en tandas de unos 10, nunca dos sobre el mismo archivo; cada uno devuelve un resumen, no el archivo.
