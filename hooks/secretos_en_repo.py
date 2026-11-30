"""Antes de escribir o editar un archivo: bloquea si un archivo versionable recibe un secreto.

Principio S1: ningún secreto en un archivo versionado. Archivos ignorados por git (por ejemplo
un .env en .gitignore) se permiten. Nunca se imprime el valor detectado.
"""
import os
import re
from pathlib import Path

import comun

PATRONES = [
    ("clave privada", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----")),
    ("clave de acceso de nube", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("clave de API de nube", re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b")),
    ("token de plataforma de código", re.compile(r"\b(?:ghp|gho|ghs|ghu)_[0-9A-Za-z]{36}\b|\bgithub_pat_[0-9A-Za-z_]{40,}\b|\bglpat-[0-9A-Za-z_\-]{20}\b")),
    ("token de mensajería", re.compile(r"\bxox[abposr]-[0-9A-Za-z\-]{10,}\b")),
    ("clave de API de pagos", re.compile(r"\b[sr]k_live_[0-9A-Za-z]{20,}\b")),
    ("clave de API de LLM", re.compile(r"\bsk-(?:ant-|proj-)?[0-9A-Za-z_\-]{32,}\b")),
    ("JWT", re.compile(r"\beyJ[0-9A-Za-z_\-]{10,}\.eyJ[0-9A-Za-z_\-]{10,}\.[0-9A-Za-z_\-]{10,}")),
    ("cadena de conexión con contraseña", re.compile(r"(?i)\b(?:password|pwd)\s*=\s*(?P<v>[^;\"'\s]{6,})")),
    ("asignación de secreto", re.compile(
        r"(?i)\b[\w.\-]*(?:password|passwd|secret|token|api[_\-]?key|access[_\-]?key|client[_\-]?secret)[\w.\-]*\s*[:=]\s*[\"'](?P<v>[^\"'\s]{8,})[\"']")),
]

MARCADOR = re.compile(r"(?i)^(?:\$\{.*\}|\$\(.*\)|\$[A-Z_][A-Z0-9_]*|<.*>|%.*%|\{\{.*\}\}|x{4,}|\*{4,}|changeme|change_me|example.*|ejemplo.*|placeholder|dummy|test.*|fake.*|ficticio.*|your.*|tu_.*|redacted)$")
EJEMPLOS_ENV = (".example", ".sample", ".template", ".dist")


def contenido(entrada):
    ti = entrada.get("tool_input") or {}
    if "content" in ti:
        return ti.get("content") or ""
    if "new_string" in ti:
        return ti.get("new_string") or ""
    if "edits" in ti:
        return "\n".join((e or {}).get("new_string") or "" for e in ti.get("edits") or [])
    return ""


def hallazgos(texto):
    salida = []
    for n, linea in enumerate(texto.splitlines(), 1):
        for nombre, patron in PATRONES:
            m = patron.search(linea)
            if not m:
                continue
            valor = m.groupdict().get("v")
            if valor and MARCADOR.match(valor.strip()):
                continue
            salida.append((n, nombre))
            break
    return salida


def principal():
    entrada = comun.leer_entrada()
    ruta = (entrada.get("tool_input") or {}).get("file_path")
    if not ruta:
        return
    carpeta = os.path.dirname(os.path.abspath(ruta))
    while carpeta and not os.path.isdir(carpeta):
        carpeta = os.path.dirname(carpeta)
    raiz = comun.raiz_repo(carpeta)
    if not raiz or comun.apagado(raiz):
        return
    codigo, _ = comun.git(["check-ignore", "-q", os.path.abspath(ruta)], raiz)
    if codigo == 0:
        return  # ignorado por git: no se versiona
    nombre = Path(ruta).name.lower()
    if nombre.startswith(".env") and not nombre.endswith(EJEMPLOS_ENV):
        comun.pretool("deny", "{} no esta en .gitignore. Agrega '.env*' (con excepcion de .env.example) a "
                              ".gitignore antes de escribirlo (principio S1).".format(Path(ruta).name))
    encontrados = hallazgos(contenido(entrada))
    if encontrados:
        detalle = ", ".join("linea {} ({})".format(n, t) for n, t in encontrados[:5])
        comun.pretool("deny", "Posible secreto en un archivo versionable {}: {}. Usa una variable de entorno o el "
                              "almacen de secretos y deja un marcador como ${{NOMBRE}} (principio S1). Si es un "
                              "falso positivo, usa un valor ficticio evidente.".format(Path(ruta).name, detalle))


if __name__ == "__main__":
    comun.ejecutar(principal)
