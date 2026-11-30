# devops-ia

Plugin de Claude Code con prácticas de DevOps agnósticas. No es la configuración de ningún proyecto: los datos de cada repo viven en su `.devops-ia.json`.

## Si te piden… lee…

| Si te piden | Lee | Corre |
|---|---|---|
| Agregar o cambiar una práctica | `principios/<tema>.md` (una regla = qué · por qué · señal) | `python herramientas/verificar.py` |
| Agregar una skill | una skill existente en `skills/` como molde | `python herramientas/verificar.py` |
| Agregar un agente | `agents/revisor-independiente.md` como molde | `python herramientas/verificar.py` |
| Cambiar un gancho | `hooks/comun.py` (contrato) y el gancho | `python -m unittest discover -s tests` |
| Cambiar la bitácora o los bloqueos | `herramientas/dar_cuenta.py` | `python -m unittest discover -s tests` |

## Invariantes

- **Agnóstico.** Ningún nombre de empresa, persona, sistema interno, host, IP, correo ni ruta personal. Los ejemplos usan `example.com` y `<marcadores>`. El verificador lo hace cumplir.
- **El plugin no trae datos de entornos**: todo lo que varía se lee de `.devops-ia.json`.
- **Los ganchos fallan abiertos**, se pueden apagar y nunca imprimen secretos (`hooks/comun.py`).
- **Skills y agentes citan principios por código** (E2, S1…) en vez de repetir el texto.
- **Python 3.8+ y solo biblioteca estándar** en ganchos y herramientas.
- Pruebas acotadas al cambio; una suite amplia se propone antes de construirse.
- Versión en `.claude-plugin/plugin.json` (semver) y entrada en `CHANGELOG.md` por cada cambio publicado.
