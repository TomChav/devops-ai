#!/usr/bin/env python3
"""Verificador determinista del plugin. Sale 1 si algo falla.

1. Estructura: manifiestos válidos, skills y agentes con frontmatter correcto, ganchos que existen,
   enlaces relativos entre archivos que resuelven.
2. Agnosticismo: ningún archivo versionado contiene rutas personales, correos, IPs, dominios reales
   ni términos vedados. Los términos vedados (nombres de empresas, personas, sistemas internos) se
   leen de la variable TERMINOS_VEDADOS (separados por coma) o del archivo local .terminos-vedados.txt,
   que nunca se versiona: así la lista no filtra lo que pretende proteger.

Uso: python herramientas/verificar.py
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
errores = []


def error(archivo, linea, msg):
    errores.append("{}:{}: {}".format(archivo, linea, msg))


def archivos_versionables():
    try:
        r = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=RAIZ, capture_output=True,
                           text=True, timeout=10)
        if r.returncode == 0:
            return [RAIZ / l for l in r.stdout.splitlines() if l and (RAIZ / l).is_file()]
    except Exception:
        pass
    return [p for p in RAIZ.rglob("*") if p.is_file() and ".git" not in p.parts]


def frontmatter(texto):
    if not texto.startswith("---"):
        return None
    fin = texto.find("\n---", 3)
    if fin < 0:
        return None
    campos = {}
    for linea in texto[3:fin].strip().splitlines():
        if ":" in linea and not linea.startswith(" "):
            k, v = linea.split(":", 1)
            campos[k.strip()] = v.strip()
    return campos


def estructura():
    for nombre in ("plugin.json", "marketplace.json"):
        ruta = RAIZ / ".claude-plugin" / nombre
        try:
            datos = json.loads(ruta.read_text(encoding="utf-8"))
        except Exception as e:
            error(ruta.relative_to(RAIZ), 1, "JSON inválido: {}".format(e))
            continue
        if nombre == "plugin.json":
            for campo in ("name", "version", "description"):
                if not datos.get(campo):
                    error(ruta.relative_to(RAIZ), 1, "falta '{}'".format(campo))

    for skill in sorted((RAIZ / "skills").glob("*/SKILL.md")):
        fm = frontmatter(skill.read_text(encoding="utf-8"))
        rel = skill.relative_to(RAIZ)
        if not fm:
            error(rel, 1, "sin frontmatter")
            continue
        if fm.get("name") != skill.parent.name:
            error(rel, 2, "name '{}' distinto de la carpeta '{}'".format(fm.get("name"), skill.parent.name))
        if len(fm.get("description", "")) < 60:
            error(rel, 3, "description muy corta para activarse bien")

    for agente in sorted((RAIZ / "agents").glob("*.md")):
        fm = frontmatter(agente.read_text(encoding="utf-8"))
        rel = agente.relative_to(RAIZ)
        if not fm or fm.get("name") != agente.stem or not fm.get("description"):
            error(rel, 1, "frontmatter debe tener name igual al archivo y description")

    ganchos = RAIZ / "hooks" / "hooks.json"
    try:
        datos = json.loads(ganchos.read_text(encoding="utf-8"))
        for evento, grupos in datos.get("hooks", {}).items():
            for g in grupos:
                for h in g.get("hooks", []):
                    m = re.search(r"run\.sh\"?\s+(\S+\.py)", h.get("command", ""))
                    if m and not (RAIZ / "hooks" / m.group(1)).exists():
                        error("hooks/hooks.json", 1, "{}: no existe {}".format(evento, m.group(1)))
    except Exception as e:
        error("hooks/hooks.json", 1, "JSON inválido: {}".format(e))

    enlace = re.compile(r"`((?:\.\./)+[\w\-./]+\.(?:md|py|json|sh|sql|yml))`")
    for md in RAIZ.rglob("*.md"):
        if ".git" in md.parts:
            continue
        for n, linea in enumerate(md.read_text(encoding="utf-8").splitlines(), 1):
            for m in enlace.finditer(linea):
                if not (md.parent / m.group(1)).resolve().exists():
                    error(md.relative_to(RAIZ), n, "enlace roto {}".format(m.group(1)))


PERMITIDOS_DOMINIO = re.compile(
    r"(?i)(^|\.)(example\.(com|org|net|internal)|localhost|github\.com|docs\.github\.com|learn\.microsoft\.com|"
    r"docs\.gitlab\.com|code\.claude\.com|docs\.anthropic\.com|semver\.org|keepachangelog\.com|opencontainers\.org)$")
REGLAS = [
    ("ruta personal", re.compile(r"(?i)\b[A-Z]:\\(?:Users|Documents and Settings)\\|/(?:Users|home)/[a-z][\w.\-]+/")),
    ("correo", re.compile(r"\b[\w.+\-]+@[\w\-]+\.[\w.\-]+\b")),
    ("IP", re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")),
]
CORREOS_OK = re.compile(r"(?i)@(example\.(com|org|net)|users\.noreply\.github\.com)$")
IPS_OK = {"127.0.0.1", "0.0.0.0"}
URL = re.compile(r"https?://([\w\-.]+)")


def terminos_vedados():
    lista = [t.strip() for t in os.environ.get("TERMINOS_VEDADOS", "").split(",") if t.strip()]
    local = RAIZ / ".terminos-vedados.txt"
    if local.exists():
        lista += [l.strip() for l in local.read_text(encoding="utf-8").splitlines()
                  if l.strip() and not l.startswith("#")]
    return [re.compile(r"(?i)(?<![\w])" + re.escape(t) + r"(?![\w])") for t in lista]


def agnosticismo():
    vedados = terminos_vedados()
    if not vedados:
        print("aviso: sin términos vedados (TERMINOS_VEDADOS o .terminos-vedados.txt); solo se aplican reglas genéricas")
    for archivo in archivos_versionables():
        rel = archivo.relative_to(RAIZ)
        if rel.name == ".terminos-vedados.txt":
            continue
        try:
            texto = archivo.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for n, linea in enumerate(texto.splitlines(), 1):
            for nombre, patron in REGLAS:
                for m in patron.finditer(linea):
                    valor = m.group(0)
                    if nombre == "correo" and CORREOS_OK.search(valor):
                        continue
                    if nombre == "IP" and valor in IPS_OK:
                        continue
                    error(rel, n, "{}: {}".format(nombre, valor))
            for m in URL.finditer(linea):
                host = m.group(1).rstrip(".")
                if not PERMITIDOS_DOMINIO.search(host) and "<" not in host:
                    error(rel, n, "dominio no genérico: {}".format(host))
            for v in vedados:
                if v.search(linea):
                    error(rel, n, "término vedado")


def main():
    estructura()
    agnosticismo()
    if errores:
        print("\n".join(errores))
        print("\n{} problema(s)".format(len(errores)))
        return 1
    print("verificacion ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
