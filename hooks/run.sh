#!/usr/bin/env sh
# Lanza un gancho en Python con el intérprete disponible. Sin Python 3.8+, no bloquea (falla abierto).
dir=$(dirname "$0")
for py in python3 python py; do
  if command -v "$py" >/dev/null 2>&1 && "$py" -c "import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)" </dev/null >/dev/null 2>&1; then
    exec "$py" "$dir/$1"
  fi
done
exit 0
