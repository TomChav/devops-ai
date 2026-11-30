"""Al cerrar un turno: frena una vez si hubo efectos sin verificar o sin reportar.

- Hubo despliegue y no se consultó la salud del entorno (principio D2).
- Hubo commit, push o despliegue y no se dio cuenta en la bitácora (principio T6).

Actúa solo en repos con .devops-ia.json. Respeta stop_hook_active (frena una sola vez por cierre).
"""
import json
import re
import sys
from pathlib import Path

import comun

COMMIT = re.compile(r"\bgit\b[^;&|\n]*\bcommit\b")
PUSH = re.compile(r"\bgit\b[^;&|\n]*\bpush\b")
DESPLIEGUE = re.compile(
    r"\b(?:kubectl|oc)\s+(?:apply|rollout|set\s+image)\b|\bhelm\s+(?:upgrade|install)\b|"
    r"\bgh\s+workflow\s+run\b|\baz\s+pipelines\s+run\b|\bglab\s+ci\s+run\b|\bterraform\s+apply\b")
REPORTE = re.compile(r"dar_cuenta\.py[\"']?\s+(?:nuevo|bloqueo\s+liberar)")


def es_prompt_real(linea):
    if linea.get("type") != "user" or linea.get("isMeta") or linea.get("isSidechain"):
        return False
    contenido = (linea.get("message") or {}).get("content")
    if isinstance(contenido, str):
        return True
    if isinstance(contenido, list):
        tipos = {(c or {}).get("type") for c in contenido if isinstance(c, dict)}
        return "tool_result" not in tipos and "text" in tipos
    return False


def comandos_del_turno(ruta):
    lineas = []
    with open(ruta, encoding="utf-8") as f:
        for texto in f:
            try:
                lineas.append(json.loads(texto))
            except ValueError:
                continue
    inicio = 0
    for i, l in enumerate(lineas):
        if es_prompt_real(l):
            inicio = i
    comandos = []
    for l in lineas[inicio:]:
        if l.get("type") != "assistant" or l.get("isSidechain"):
            continue
        for c in (l.get("message") or {}).get("content") or []:
            if isinstance(c, dict) and c.get("type") == "tool_use" and c.get("name") in ("Bash", "PowerShell"):
                comandos.append(((c.get("input") or {}).get("command") or ""))
    return comandos


def principal():
    entrada = comun.leer_entrada()
    if entrada.get("stop_hook_active"):
        return
    raiz = comun.raiz_repo(entrada.get("cwd") or ".")
    if not raiz or comun.apagado(raiz):
        return
    config = comun.cargar_config(raiz)
    if not config:
        return
    ruta = entrada.get("transcript_path")
    if not ruta or not Path(ruta).exists():
        return
    comandos = comandos_del_turno(ruta)
    if not comandos:
        return

    desplegar_cfg = [(config.get("comandos") or {}).get(k) or "" for k in ("desplegar_qa", "desplegar_prod", "revertir")]
    desplegar_cfg = [c.strip() for c in desplegar_cfg if c.strip()]
    rama = config.get("rama_principal") or "main"

    def es_despliegue(c):
        if any(d in c for d in desplegar_cfg) or DESPLIEGUE.search(c):
            return True
        return bool(PUSH.search(c) and re.search(r"\b" + re.escape(rama) + r"\b", c))

    salud = (config.get("salud") or {}).get("ruta") or "/health"
    urls = [((config.get("entornos") or {}).get(e) or {}).get("url") or "" for e in (config.get("entornos") or {})]
    verifico = any(salud in c or any(u and u in c for u in urls) for c in comandos)
    desplego = any(es_despliegue(c) for c in comandos)
    efectos = desplego or any(COMMIT.search(c) or PUSH.search(c) for c in comandos)
    reporto = any(REPORTE.search(c) for c in comandos)
    exigir = (config.get("transparencia") or {}).get("exigir_reporte", True)

    razones = []
    if desplego and not verifico:
        razones.append("Hubo un despliegue en este turno y no se consulto la salud del entorno ({}). Verifica que "
                       "responda el commit esperado (principio D2).".format(salud))
    if efectos and exigir and not reporto:
        razones.append("Hubo commit, push o despliegue sin dar cuenta. Registra el hecho con evidencia "
                       "(skill dar-cuenta) o explica por que no corresponde (principio T6).")
    if not razones:
        return
    registrar_frenado(entrada, raiz)
    comun.bloquear_cierre(" ".join(razones))


def registrar_frenado(entrada, raiz):
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "herramientas"))
        import dar_cuenta
        dar_cuenta.anexar(dar_cuenta.carpeta_datos(), {
            "ts": dar_cuenta.iso(dar_cuenta.ahora()), "sesion": entrada.get("session_id", "")[:12],
            "proyecto": raiz.name, "tarea": "", "evento": "cierre_frenado", "origen": "inferido",
            "evidencia": "gancho de cierre", "hecho": "cierre frenado por efectos sin verificar o sin reporte",
            "decision": "", "siguiente": ""})
    except Exception:
        pass


if __name__ == "__main__":
    comun.ejecutar(principal)
