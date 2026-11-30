"""Antes de un git push: pide confirmación si van commits de otro autor o si es un push forzado.

Principio R3: solo se empujan commits propios; lo ajeno se separa o se consulta.
"""
import re
import shlex

import comun

PUSH = re.compile(r"\bgit\b(?:\s+-C\s+(?P<ruta>\"[^\"]+\"|'[^']+'|\S+))?[^;&|\n]*?\bpush\b(?P<resto>[^;&|\n]*)")
FORZADO = re.compile(r"(?:^|\s)(?:-f|--force(?:-with-lease)?(?:=\S+)?)(?:\s|$)")


def principal():
    entrada = comun.leer_entrada()
    comando = (entrada.get("tool_input") or {}).get("command") or ""
    m = PUSH.search(comando)
    if not m:
        return
    cwd = entrada.get("cwd") or "."
    if m.group("ruta"):
        cwd = shlex.split(m.group("ruta"))[0]
    raiz = comun.raiz_repo(cwd)
    if not raiz or comun.apagado(raiz):
        return
    razones = []
    if FORZADO.search(m.group("resto") or ""):
        razones.append("push forzado: reescribe historia remota que otros pueden tener")

    _, propio = comun.git(["config", "user.email"], raiz)
    codigo, upstream = comun.git(["rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}"], raiz)
    if codigo != 0 or not upstream:
        rama = comun.cargar_config(raiz).get("rama_principal") or "main"
        upstream = "origin/" + rama
    codigo, log = comun.git(["log", "--format=%h%x09%ae%x09%s", upstream + "..HEAD"], raiz)
    if codigo == 0 and log and propio:
        ajenos = [l.split("\t") for l in log.splitlines() if l.split("\t")[1].lower() != propio.lower()]
        if ajenos:
            muestra = "; ".join("{} {} '{}'".format(h, a, s[:50]) for h, a, s in ajenos[:5])
            extra = " (+{} más)".format(len(ajenos) - 5) if len(ajenos) > 5 else ""
            razones.append("{} commit(s) de otro autor en {}..HEAD: {}{}. Empuja solo lo propio "
                           "(cherry-pick o rebase) o confirma con su autor".format(len(ajenos), upstream, muestra, extra))
    if razones:
        comun.pretool("ask", " | ".join(razones))


if __name__ == "__main__":
    comun.ejecutar(principal)
