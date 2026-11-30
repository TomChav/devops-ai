#!/usr/bin/env bash
# Despliegue genérico con contenedores: un script para todos los entornos (E4).
# Uso: desplegar.sh <entorno> <tag> <url-salud>
# Espera: compose.<entorno>.yml, entornos/<entorno>.env (valores NO secretos versionados)
# y los secretos como variables de entorno del pipeline.
# Pasos: validar → generar .env → respaldar → reemplazar → verificar → revertir si falla (D3, D4).
set -euo pipefail

ENTORNO="${1:?entorno}"
TAG="${2:?tag}"
DIR="${DESTINO:-/srv/app-$ENTORNO}"
COMPOSE="compose.$ENTORNO.yml"
SALUD_URL="${3:?url del endpoint de salud del entorno}"
INTENTOS="${INTENTOS:-30}"
SECRETOS=(${SECRETOS_REQUERIDOS:-})                 # nombres de variables secretas que deben venir del pipeline
T="timeout 120"                                      # D5: todo comando externo con tiempo límite

log() { printf '%s %s\n' "$(date +%Y-%m-%dT%H:%M:%S%z)" "$*"; }

# 1. Validar secretos (S2): presentes, sin variables sin resolver, sin comillas sobrantes.
for s in "${SECRETOS[@]}"; do
  v="${!s:-}"
  [[ -z "$v" ]] && { log "Falta el secreto $s"; exit 1; }
  [[ "$v" == *'$('* || "$v" == *'${'* ]] && { log "El secreto $s no se resolvió"; exit 1; }
  [[ "$v" == \"*\" || "$v" == \'*\' ]] && { log "El secreto $s trae comillas sobrantes"; exit 1; }
done

# 2. Generar el .env del entorno con permisos restringidos.
mkdir -p "$DIR"
umask 077
NUEVO="$DIR/.env.nuevo"
{
  echo "# Generado por el pipeline. No editar a mano."
  cat "entornos/$ENTORNO.env"
  for s in "${SECRETOS[@]}"; do printf '%s=%s\n' "$s" "${!s}"; done
  echo "APP_ENTORNO=$ENTORNO"
  echo "APP_TAG=$TAG"
} > "$NUEVO"
chmod 600 "$NUEVO"
for s in "${SECRETOS[@]}"; do unset "$s"; done     # evita que compose interpole el entorno por encima del .env

# 3. El .env nuevo no puede perder variables respecto del vigente (S3).
if [[ -f "$DIR/.env" ]]; then
  faltan=$(comm -23 <(grep -oE '^[A-Z_][A-Z0-9_]*' "$DIR/.env" | sort -u) <(grep -oE '^[A-Z_][A-Z0-9_]*' "$NUEVO" | sort -u) || true)
  [[ -n "$faltan" ]] && { log "El .env nuevo pierde variables: $faltan"; rm -f "$NUEVO"; exit 1; }
fi

# 4. Respaldar (D3).
PRIMERO=1
if [[ -f "$DIR/.env" ]]; then
  PRIMERO=0
  cp "$DIR/.env" "$DIR/.env.anterior"
  cp "$DIR/compose.yaml" "$DIR/compose.yaml.anterior"
fi
mv "$NUEVO" "$DIR/.env"
cp "$COMPOSE" "$DIR/compose.yaml"

# 5. Reemplazar.
$T docker compose -f "$DIR/compose.yaml" --env-file "$DIR/.env" pull
$T docker compose -f "$DIR/compose.yaml" --env-file "$DIR/.env" up -d --remove-orphans

# 6. Verificar (D2): la salud debe responder el tag y el entorno esperados.
verificar() {
  local esperado="$1"
  for _ in $(seq "$INTENTOS"); do
    r=$(curl -fsS --max-time 5 "$SALUD_URL" 2>/dev/null || true)
    if [[ "$r" == *"\"$esperado"* && "$r" == *"$ENTORNO"* ]]; then return 0; fi
    sleep 2
  done
  return 1
}

if verificar "$TAG"; then
  log "Desplegado $TAG en $ENTORNO"
  exit 0
fi

# 7. Revertir y verificar la reversión (D4).
log "Verificación fallida; revirtiendo"
if [[ "$PRIMERO" == 1 ]]; then
  $T docker compose -f "$DIR/compose.yaml" down
  log "Primer despliegue fallido: servicio bajado"
  exit 1
fi
mv "$DIR/.env.anterior" "$DIR/.env"
mv "$DIR/compose.yaml.anterior" "$DIR/compose.yaml"
$T docker compose -f "$DIR/compose.yaml" --env-file "$DIR/.env" up -d --remove-orphans
ANTERIOR=$(grep -E '^APP_TAG=' "$DIR/.env" | cut -d= -f2)
if verificar "$ANTERIOR"; then
  log "Revertido a $ANTERIOR"
else
  log "La reversión tampoco verificó: entorno en estado desconocido, requiere una persona"
fi
exit 1
