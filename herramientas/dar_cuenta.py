#!/usr/bin/env python3
"""Bitácora de transparencia y bloqueos de recursos compartidos.

Subcomandos:
  nuevo        registra un hecho verificado (solo anexar)
  ver          lista reportes recientes
  showcase     resumen en Markdown del trabajo de un período, por impacto
  cumplimiento reportes y cierres frenados por sesión
  bloqueo      tomar | liberar | ver  un recurso compartido (tipo:objeto)

Ubicación de los datos (compartida por todas las sesiones del equipo en este equipo):
  $DEVOPS_IA_DIR, o "transparencia.carpeta" de .devops-ia.json, o ~/.devops-ia/

Códigos de salida: 0 ok · 1 error de uso · 3 recurso ocupado por otro dueño.
Solo biblioteca estándar; Python 3.8+.
"""
import argparse
import contextlib
import datetime as dt
import json
import os
import subprocess
import sys
import time
from pathlib import Path

EVENTOS = ["tomada", "resuelta", "nueva", "bloqueo", "decision", "qa", "produccion", "otro", "cierre_frenado"]
ORIGENES = ["dictado", "inferido"]
VENCE_HORAS = 4
OCUPADO = 3


# ---------- utilidades ----------

def ahora():
    return dt.datetime.now().astimezone()


def iso(t):
    return t.isoformat(timespec="seconds")


def raiz_repo(cwd=None):
    try:
        r = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=cwd, capture_output=True,
                           text=True, timeout=5)
        return Path(r.stdout.strip()) if r.returncode == 0 and r.stdout.strip() else None
    except Exception:
        return None


def config_repo():
    raiz = raiz_repo()
    if raiz and (raiz / ".devops-ia.json").exists():
        try:
            return json.loads((raiz / ".devops-ia.json").read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def carpeta_datos():
    if os.environ.get("DEVOPS_IA_DIR"):
        d = Path(os.environ["DEVOPS_IA_DIR"])
    else:
        c = (config_repo().get("transparencia") or {}).get("carpeta")
        d = Path(os.path.expanduser(c)) if c else Path.home() / ".devops-ia"
    d.mkdir(parents=True, exist_ok=True)
    return d


@contextlib.contextmanager
def candado(d):
    f = open(d / ".candado", "a+")
    try:
        if os.name == "nt":
            import msvcrt
            for _ in range(100):
                try:
                    f.seek(0)
                    msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
                    break
                except OSError:
                    time.sleep(0.05)
        else:
            import fcntl
            fcntl.flock(f, fcntl.LOCK_EX)
        yield
    finally:
        try:
            if os.name == "nt":
                import msvcrt
                f.seek(0)
                msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
        except OSError:
            pass
        f.close()


def escribir_atomico(ruta, texto):
    tmp = ruta.with_suffix(ruta.suffix + ".tmp")
    tmp.write_text(texto, encoding="utf-8")
    for i in range(20):
        try:
            os.replace(tmp, ruta)
            return
        except PermissionError:
            time.sleep(0.05 * (i + 1))
    os.replace(tmp, ruta)


def anexar(d, registro):
    with candado(d):
        with open(d / "bitacora.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(registro, ensure_ascii=False) + "\n")


def leer_bitacora(d):
    ruta = d / "bitacora.jsonl"
    if not ruta.exists():
        return []
    salida = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        try:
            salida.append(json.loads(linea))
        except ValueError:
            continue
    return salida


def desde(texto):
    """'7d', '24h' o fecha AAAA-MM-DD."""
    if not texto:
        return ahora() - dt.timedelta(days=7)
    if texto[-1] in "dh" and texto[:-1].isdigit():
        n = int(texto[:-1])
        return ahora() - (dt.timedelta(days=n) if texto[-1] == "d" else dt.timedelta(hours=n))
    return dt.datetime.fromisoformat(texto).astimezone()


def filtrar(regs, args):
    t0 = desde(getattr(args, "desde", None))
    out = []
    for r in regs:
        try:
            if dt.datetime.fromisoformat(r["ts"]) < t0:
                continue
        except (KeyError, ValueError):
            continue
        if getattr(args, "proyecto", None) and r.get("proyecto") != args.proyecto:
            continue
        out.append(r)
    return out


# ---------- subcomandos ----------

def c_nuevo(a):
    if a.evento != "cierre_frenado" and not a.evidencia.strip():
        print("Falta --evidencia: solo se reportan hechos verificados (commit, corrida, salud, prueba o palabra textual).",
              file=sys.stderr)
        return 1
    raiz = raiz_repo()
    r = {
        "ts": iso(ahora()),
        "sesion": a.sesion,
        "proyecto": a.proyecto or (raiz.name if raiz else ""),
        "tarea": a.tarea or "",
        "evento": a.evento,
        "origen": a.origen,
        "evidencia": a.evidencia,
        "hecho": a.hecho,
        "decision": a.decision or "",
        "siguiente": a.siguiente or "",
    }
    anexar(carpeta_datos(), r)
    print(aviso(r))
    return 0


def aviso(r):
    lineas = ["[{}] {}{}: {}".format(r["evento"], r["proyecto"], " #" + r["tarea"] if r["tarea"] else "", r["hecho"])]
    if r.get("decision"):
        lineas.append("Decide: " + r["decision"])
    lineas.append("Siguiente: " + (r.get("siguiente") or "—") + "  · evidencia: " + r["evidencia"])
    return "\n".join(lineas)


def c_ver(a):
    for r in filtrar(leer_bitacora(carpeta_datos()), a):
        print("{}  {:<14} {:<10} {}  [{}]".format(r["ts"], r.get("sesion", ""), r["evento"], r.get("hecho", ""),
                                                   r.get("evidencia", "")))
    return 0


ORDEN_IMPACTO = [("produccion", "En producción"), ("qa", "En QA"), ("resuelta", "Resuelto"),
                 ("decision", "Decisiones"), ("bloqueo", "Bloqueos"), ("tomada", "En curso"),
                 ("nueva", "Nuevo trabajo detectado"), ("otro", "Otros hechos")]


def c_showcase(a):
    regs = [r for r in filtrar(leer_bitacora(carpeta_datos()), a) if r["evento"] != "cierre_frenado"]
    t0 = desde(a.desde)
    print("# Trabajo coordinado desde {}\n".format(t0.strftime("%Y-%m-%d %H:%M %z")))
    if not regs:
        print("Sin reportes en el período.")
        return 0
    proyectos = sorted({r.get("proyecto", "") for r in regs})
    sesiones = sorted({r.get("sesion", "") for r in regs})
    print("{} hechos · {} proyectos · {} sesiones o agentes\n".format(len(regs), len(proyectos), len(sesiones)))
    for evento, titulo in ORDEN_IMPACTO:
        grupo = [r for r in regs if r["evento"] == evento]
        if not grupo:
            continue
        print("## {} ({})\n".format(titulo, len(grupo)))
        for r in grupo:
            tarea = " #" + r["tarea"] if r.get("tarea") else ""
            print("- **{}{}** — {}  ".format(r.get("proyecto", ""), tarea, r.get("hecho", "")))
            extra = "  evidencia: {} · {} · {} ({})".format(r.get("evidencia", ""), r.get("sesion", ""),
                                                           r["ts"][:16].replace("T", " "), r.get("origen", ""))
            if r.get("decision"):
                extra += " · decide: " + r["decision"]
            print(extra)
        print()
    return 0


def c_cumplimiento(a):
    regs = filtrar(leer_bitacora(carpeta_datos()), a)
    tabla = {}
    for r in regs:
        s = tabla.setdefault(r.get("sesion", "?"), {"reportes": 0, "cierres_frenados": 0})
        if r["evento"] == "cierre_frenado":
            s["cierres_frenados"] += 1
        else:
            s["reportes"] += 1
    print("{:<24} {:>9} {:>17}".format("sesion", "reportes", "cierres_frenados"))
    for s, v in sorted(tabla.items()):
        print("{:<24} {:>9} {:>17}".format(s, v["reportes"], v["cierres_frenados"]))
    return 0


def leer_bloqueos(d):
    ruta = d / "bloqueos.json"
    if not ruta.exists():
        return {}
    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except ValueError:
        return {}


def vigente(b):
    try:
        return dt.datetime.fromisoformat(b["vence"]) > ahora()
    except (KeyError, ValueError):
        return False


def c_bloqueo(a):
    d = carpeta_datos()
    if a.accion == "ver":
        for rec, b in sorted(leer_bloqueos(d).items()):
            estado = "vigente" if vigente(b) else "VENCIDO"
            print("{:<32} {:<16} {:<8} hasta {}  · {}".format(rec, b["dueno"], estado, b["vence"][:16], b["motivo"]))
        return 0
    if not a.recurso or ":" not in a.recurso:
        print("Recurso con forma tipo:objeto (qa:<app>, pipeline:<id>, rama:<repo>/<rama>, carpeta:<repo>).",
              file=sys.stderr)
        return 1
    with candado(d):
        bloqueos = leer_bloqueos(d)
        actual = bloqueos.get(a.recurso)
        if a.accion == "tomar":
            if actual and vigente(actual) and actual["dueno"] != a.dueno:
                print("OCUPADO por {} hasta {} ({}). No actúes; coordina con su dueño.".format(
                    actual["dueno"], actual["vence"][:16], actual["motivo"]), file=sys.stderr)
                return OCUPADO
            bloqueos[a.recurso] = {"dueno": a.dueno, "motivo": a.motivo or "", "desde": iso(ahora()),
                                   "vence": iso(ahora() + dt.timedelta(hours=a.horas))}
            escribir_atomico(d / "bloqueos.json", json.dumps(bloqueos, ensure_ascii=False, indent=1))
            print("Tomado {} hasta {}".format(a.recurso, bloqueos[a.recurso]["vence"][:16]))
            return 0
        # liberar
        if not actual:
            print("No estaba tomado.")
            return 0
        if actual["dueno"] != a.dueno and not a.forzar:
            print("Es de {}. Solo su dueño libera; para forzar usa --forzar con --motivo.".format(actual["dueno"]),
                  file=sys.stderr)
            return OCUPADO
        if a.recurso.startswith("qa:") and not a.salud:
            print("Un entorno se libera con evidencia de que quedó sano: --salud \"<respuesta del endpoint>\".",
                  file=sys.stderr)
            return 1
        del bloqueos[a.recurso]
        escribir_atomico(d / "bloqueos.json", json.dumps(bloqueos, ensure_ascii=False, indent=1))
    print("Liberado {}{}".format(a.recurso, " (forzado: {})".format(a.motivo) if a.forzar else ""))
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sesion_def = os.environ.get("DEVOPS_IA_SESION", "")

    n = sub.add_parser("nuevo")
    n.add_argument("--sesion", default=sesion_def, required=not sesion_def)
    n.add_argument("--proyecto")
    n.add_argument("--tarea")
    n.add_argument("--evento", choices=EVENTOS, required=True)
    n.add_argument("--origen", choices=ORIGENES, default="inferido")
    n.add_argument("--evidencia", default="")
    n.add_argument("--hecho", required=True)
    n.add_argument("--decision", help="decisión pendiente y de quién")
    n.add_argument("--siguiente")

    for nombre in ("ver", "showcase", "cumplimiento"):
        s = sub.add_parser(nombre)
        s.add_argument("--desde", help="7d, 24h o AAAA-MM-DD (por defecto 7d)")
        s.add_argument("--proyecto")

    b = sub.add_parser("bloqueo")
    b.add_argument("accion", choices=["tomar", "liberar", "ver"])
    b.add_argument("recurso", nargs="?")
    b.add_argument("--dueno", default=sesion_def)
    b.add_argument("--motivo")
    b.add_argument("--horas", type=float, default=VENCE_HORAS)
    b.add_argument("--salud")
    b.add_argument("--forzar", action="store_true")

    a = p.parse_args(argv)
    if a.cmd == "bloqueo" and a.accion != "ver" and not a.dueno:
        print("Falta --dueno (o la variable DEVOPS_IA_SESION).", file=sys.stderr)
        return 1
    return {"nuevo": c_nuevo, "ver": c_ver, "showcase": c_showcase, "cumplimiento": c_cumplimiento,
            "bloqueo": c_bloqueo}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
