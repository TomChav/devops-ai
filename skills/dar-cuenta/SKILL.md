---
name: dar-cuenta
description: Levanta la mano y registra un hecho verificado del trabajo (tarea tomada o resuelta, bloqueo, decisión, paso a QA o a producción) en la bitácora compartida, con evidencia, y toma o libera bloqueos sobre recursos compartidos. Úsala justo después de un commit, push, despliegue o escritura en un sistema compartido, cuando aparezca un bloqueo o una decisión de otra persona, cuando digan "reporta", "avisa", "da cuenta", "levanta la mano", y antes de usar un entorno, pipeline o rama compartida.
---

# Dar cuenta

Principios: `../../principios/transparencia-y-rendicion.md` (T1–T6, T10), `../../principios/ramas-y-coordinacion.md` (R5, R6).

Herramienta: `python ../../herramientas/dar_cuenta.py` (ruta relativa a esta skill; resuélvela a absoluta). Si `python` no existe, prueba `python3` o `py`.

## Reportar un hecho

Reporta **en el momento**, uno por hecho, solo con evidencia:

```
python <ruta>/dar_cuenta.py nuevo --sesion "<tu identificador>" --evento <tomada|resuelta|nueva|bloqueo|decision|qa|produccion|otro> \
  --origen <dictado|inferido> --evidencia "<commit, corrida, respuesta de salud, prueba o cita textual>" \
  --hecho "<qué pasó, una línea>" [--tarea <id>] [--decision "<qué y quién decide>"] [--siguiente "<próximo paso>"]
```

- `dictado`: lo dijo una persona con autoridad. `inferido`: lo dedujiste tú.
- Sin evidencia no se reporta: lo que está en discusión no es un hecho.
- Un bloqueo dice quién lo destraba (`--decision`).
- Muestra a la persona el aviso de tres líneas que imprime el comando. Si el equipo tiene un canal (chat, tablero), ese aviso es lo que se pega.

## Bloqueos de recursos compartidos

Antes de desplegar a un entorno compartido, correr un pipeline compartido o escribir en una rama o carpeta que usan otras sesiones:

```
python <ruta>/dar_cuenta.py bloqueo tomar qa:<app> --dueno "<tu identificador>" --motivo "<para qué>" [--horas 2]
```

- Código 3 = ocupado por otro: **no actúes**; avisa a la persona y coordina con el dueño del bloqueo.
- Al terminar: `bloqueo liberar <recurso> --dueno "<tu identificador>"`. Un entorno (`qa:`) se libera con `--salud "<respuesta del endpoint de salud>"`.
- `bloqueo ver` muestra los vigentes y vencidos.

## Identificador de sesión

Usa un identificador estable para toda la sesión (por ejemplo, el nombre de la tarea o del agente). Si la variable `DEVOPS_IA_SESION` está definida, se usa por defecto.
