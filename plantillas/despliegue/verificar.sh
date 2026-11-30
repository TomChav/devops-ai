#!/usr/bin/env bash
# Verificación independiente del despliegue (D2): el endpoint de salud debe responder el commit esperado.
# Uso: verificar.sh <url-salud> <commit> [intentos]
set -uo pipefail
URL="${1:?url de salud}"; ESPERADO="${2:?commit}"; INTENTOS="${3:-30}"
for i in $(seq "$INTENTOS"); do
  r=$(timeout 10 curl -fsS --max-time 5 "$URL" 2>/dev/null || true)
  if [[ "$r" == *"\"commit\":\"$ESPERADO"* || "$r" == *"\"commit\": \"$ESPERADO"* ]]; then
    echo "OK $URL responde $ESPERADO"; exit 0
  fi
  sleep 2
done
echo "FALLA $URL no responde $ESPERADO tras $INTENTOS intentos. Última respuesta: ${r:-<vacía>}"
exit 1
