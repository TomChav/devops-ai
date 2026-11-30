"""Utilidades compartidas de los ganchos de devops-ia.

Contrato de todos los ganchos:
- Nunca rompen: cualquier error propio termina en exit 0 sin decisión (fallan abiertos).
- Se apagan con DEVOPS_IA_HOOKS=0, con un archivo .devops-ia.off en la raíz del repo
  o con ~/.devops-ia/hooks.off.
- Salida JSON en ASCII; nunca imprimen secretos.
"""
import json
import os
import subprocess
import sys
from pathlib import Path


def leer_entrada():
    try:
        return json.loads(sys.stdin.read() or "{}")
    except ValueError:
        return {}


def git(args, cwd, timeout=8):
    try:
        r = subprocess.run(["git"] + list(args), cwd=cwd, capture_output=True, text=True, timeout=timeout)
        return r.returncode, r.stdout.strip()
    except Exception:
        return 1, ""


def raiz_repo(cwd):
    if not cwd or not os.path.isdir(cwd):
        return None
    codigo, salida = git(["rev-parse", "--show-toplevel"], cwd)
    return Path(salida) if codigo == 0 and salida else None


def apagado(raiz):
    if os.environ.get("DEVOPS_IA_HOOKS", "1") == "0":
        return True
    if (Path.home() / ".devops-ia" / "hooks.off").exists():
        return True
    return bool(raiz and (raiz / ".devops-ia.off").exists())


def cargar_config(raiz):
    if not raiz:
        return {}
    ruta = raiz / ".devops-ia.json"
    if not ruta.exists():
        return {}
    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except Exception:
        return {}


def responder(objeto):
    sys.stdout.write(json.dumps(objeto, ensure_ascii=True))
    sys.exit(0)


def pretool(decision, razon):
    """decision: 'ask' o 'deny'."""
    responder({"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                      "permissionDecision": decision,
                                      "permissionDecisionReason": "[devops-ia] " + razon}})


def bloquear_cierre(razon):
    responder({"decision": "block", "reason": "[devops-ia] " + razon})


def ejecutar(funcion):
    try:
        funcion()
    except SystemExit:
        raise
    except Exception:
        sys.exit(0)
    sys.exit(0)
