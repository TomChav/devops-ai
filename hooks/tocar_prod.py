"""Antes de un comando de terminal: pide confirmación si apunta a producción.

Producción se identifica por los marcadores declarados en .devops-ia.json
(entornos.prod.marcadores y el host de entornos.prod.url). Sin configuración, no actúa.
Una consulta de solo lectura al endpoint de salud no pide confirmación.
"""
import re
from urllib.parse import urlparse

import comun

ESCRITURA_HTTP = re.compile(r"(?i)(-X\s*(POST|PUT|PATCH|DELETE)|--data|\s-d\s|-Method\s+(Post|Put|Patch|Delete))")


def marcadores(config):
    prod = (config.get("entornos") or {}).get("prod") or {}
    lista = [m for m in (prod.get("marcadores") or []) if isinstance(m, str) and m.strip()]
    host = urlparse(prod.get("url") or "").hostname
    if host:
        lista.append(host)
    return lista


def principal():
    entrada = comun.leer_entrada()
    comando = (entrada.get("tool_input") or {}).get("command") or ""
    if not comando:
        return
    raiz = comun.raiz_repo(entrada.get("cwd") or ".")
    if not raiz or comun.apagado(raiz):
        return
    config = comun.cargar_config(raiz)
    bajo = comando.lower()
    tocados = [m for m in marcadores(config) if m.lower() in bajo]
    if not tocados:
        return
    ruta_salud = ((config.get("salud") or {}).get("ruta") or "/health").lower()
    if ruta_salud in bajo and not ESCRITURA_HTTP.search(comando):
        return
    comun.pretool("ask", "El comando apunta a PRODUCCION ({}). Confirma que hay una orden explicita "
                         "para esta accion y que no existe una via por el pipeline.".format(", ".join(sorted(set(tocados)))))


if __name__ == "__main__":
    comun.ejecutar(principal)
