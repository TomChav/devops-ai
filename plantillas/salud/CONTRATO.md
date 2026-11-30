# Contrato del endpoint de salud

Principios: O1–O4, D2, E5.

## `GET /health` (liviano)

- Sin autenticación, sin tocar dependencias, responde en menos de 100 ms.
- Respuesta 200, JSON compacto:

```json
{
  "estado": "ok",
  "commit": "a1b2c3d",
  "origen_commit": "imagen",
  "entorno": "qa",
  "iniciado": "2030-01-01T09:00:00-03:00",
  "interruptores": { "solo_lectura": false, "funcion_x": true }
}
```

| Campo | Regla |
|---|---|
| `commit` | El que se grabó al construir (variable de construcción o etiqueta OCI). Si no se conoce: `"desconocido"`, nunca vacío. |
| `origen_commit` | De dónde salió el commit: `imagen`, `variable`, `git`. Permite detectar construcciones manuales. |
| `entorno` | El declarado por configuración (`APP_ENTORNO`). |
| `interruptores` | Banderas y kill-switches activos. Nacen apagados. |

Prohibido: secretos, cadenas de conexión, datos personales, rutas internas, versiones de dependencias explotables.

## `GET /health/deep` (profunda)

- Puede exigir autenticación interna.
- Comprueba cada dependencia con tiempo límite propio (base de datos, almacenamiento, colas, servicios externos).
- 200 si todas están bien; **503** si alguna falla, indicando cuál (sin detalles sensibles):

```json
{ "estado": "degradado", "commit": "a1b2c3d", "entorno": "qa",
  "dependencias": { "base": "ok", "almacenamiento": "error", "cola": "ok" } }
```

## Uso en el pipeline

`verificar.sh <url>/health <commit>`: reintenta hasta N veces y termina en 0 solo si `commit` empieza por el esperado y `entorno` es el del destino. Si el servicio tiene varios procesos (web, trabajadores), cada uno expone su salud o reporta un latido que la salud principal publica (O3).
