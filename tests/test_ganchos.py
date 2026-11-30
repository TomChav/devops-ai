"""Pruebas acotadas de los ganchos y de la bitácora. Solo biblioteca estándar.

Uso: python -m unittest discover -s tests
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
GANCHOS = RAIZ / "hooks"


def correr(script, entrada, env=None):
    e = dict(os.environ, **(env or {}))
    r = subprocess.run([sys.executable, str(GANCHOS / script)], input=json.dumps(entrada), capture_output=True,
                       text=True, env=e, timeout=30)
    return json.loads(r.stdout) if r.stdout.strip() else {}


def git(cwd, *args, email="yo@example.com"):
    env = dict(os.environ, GIT_AUTHOR_EMAIL=email, GIT_COMMITTER_EMAIL=email, GIT_AUTHOR_NAME="x",
               GIT_COMMITTER_NAME="x")
    subprocess.run(["git"] + list(args), cwd=cwd, check=True, capture_output=True, env=env)


class Repo:
    def __enter__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        git(self.dir, "init", "-q", "-b", "main")
        git(self.dir, "config", "user.email", "yo@example.com")
        (self.dir / ".gitignore").write_text(".env\n", encoding="utf-8")
        git(self.dir, "add", ".")
        git(self.dir, "commit", "-qm", "inicio")
        return self.dir

    def __exit__(self, *a):
        self.tmp.cleanup()


class Secretos(unittest.TestCase):
    clave = "AKIA" + "Z" * 16  # construida para no ser un secreto literal en este archivo

    def test_bloquea_secreto_en_archivo_versionable(self):
        with Repo() as d:
            r = correr("secretos_en_repo.py", {"tool_input": {"file_path": str(d / "config.py"),
                                                              "content": "k = '{}'".format(self.clave)}})
            self.assertEqual(r["hookSpecificOutput"]["permissionDecision"], "deny")
            self.assertNotIn(self.clave, json.dumps(r))

    def test_permite_archivo_ignorado_y_marcadores(self):
        with Repo() as d:
            self.assertEqual(correr("secretos_en_repo.py", {"tool_input": {
                "file_path": str(d / ".env"), "content": "K={}".format(self.clave)}}), {})
            self.assertEqual(correr("secretos_en_repo.py", {"tool_input": {
                "file_path": str(d / "app.yml"), "content": "password: \"${DB_PASSWORD}\""}}), {})


class CommitsAjenos(unittest.TestCase):
    def test_pide_confirmacion_con_commit_ajeno(self):
        with Repo() as d:
            git(d, "update-ref", "refs/remotes/origin/main", "HEAD")
            (d / "a.txt").write_text("a", encoding="utf-8")
            git(d, "add", ".")
            git(d, "commit", "-qm", "ajeno", email="otro@example.com")
            r = correr("commits_ajenos.py", {"cwd": str(d), "tool_input": {"command": "git push origin main"}})
            self.assertEqual(r["hookSpecificOutput"]["permissionDecision"], "ask")
            self.assertIn("otro@example.com", r["hookSpecificOutput"]["permissionDecisionReason"])

    def test_silencio_con_commits_propios(self):
        with Repo() as d:
            git(d, "update-ref", "refs/remotes/origin/main", "HEAD")
            (d / "a.txt").write_text("a", encoding="utf-8")
            git(d, "add", ".")
            git(d, "commit", "-qm", "propio")
            self.assertEqual(correr("commits_ajenos.py", {"cwd": str(d), "tool_input": {"command": "git push"}}), {})


class TocarProd(unittest.TestCase):
    def test_marcador_de_prod_pide_confirmacion_y_salud_no(self):
        with Repo() as d:
            (d / ".devops-ia.json").write_text(json.dumps({"salud": {"ruta": "/health"}, "entornos": {
                "prod": {"url": "https://app.example.com", "marcadores": ["db-prod.example.internal"]}}}),
                encoding="utf-8")
            r = correr("tocar_prod.py", {"cwd": str(d), "tool_input": {
                "command": "psql -h db-prod.example.internal -c 'delete from t'"}})
            self.assertEqual(r["hookSpecificOutput"]["permissionDecision"], "ask")
            self.assertEqual(correr("tocar_prod.py", {"cwd": str(d), "tool_input": {
                "command": "curl -fsS https://app.example.com/health"}}), {})


class Cierre(unittest.TestCase):
    def transcript(self, d, comandos):
        ruta = d / "t.jsonl"
        lineas = [{"type": "user", "message": {"content": "despliega"}}]
        for c in comandos:
            lineas.append({"type": "assistant", "message": {"content": [
                {"type": "tool_use", "name": "Bash", "input": {"command": c}}]}})
        ruta.write_text("\n".join(json.dumps(l) for l in lineas), encoding="utf-8")
        return ruta

    def test_frena_despliegue_sin_salud_ni_reporte_y_deja_pasar_completo(self):
        with Repo() as d, tempfile.TemporaryDirectory() as datos:
            (d / ".devops-ia.json").write_text(json.dumps({"rama_principal": "main"}), encoding="utf-8")
            env = {"DEVOPS_IA_DIR": datos}
            r = correr("cierre.py", {"cwd": str(d), "transcript_path": str(self.transcript(d, [
                "git push origin main"]))}, env)
            self.assertEqual(r.get("decision"), "block")
            self.assertIn("cierre_frenado", (Path(datos) / "bitacora.jsonl").read_text(encoding="utf-8"))
            ok = correr("cierre.py", {"cwd": str(d), "transcript_path": str(self.transcript(d, [
                "git push origin main", "curl https://qa.example.com/health",
                "python dar_cuenta.py nuevo --evento qa --hecho x --evidencia y"]))}, env)
            self.assertEqual(ok, {})
            self.assertEqual(correr("cierre.py", {"cwd": str(d), "stop_hook_active": True,
                                                  "transcript_path": str(self.transcript(d, ["git push origin main"]))},
                                    env), {})


class Bitacora(unittest.TestCase):
    def test_reporte_sin_evidencia_se_rechaza_y_bloqueo_ocupado_sale_3(self):
        herramienta = [sys.executable, str(RAIZ / "herramientas" / "dar_cuenta.py")]
        with tempfile.TemporaryDirectory() as datos:
            env = dict(os.environ, DEVOPS_IA_DIR=datos)
            r = subprocess.run(herramienta + ["nuevo", "--sesion", "a", "--evento", "qa", "--hecho", "x"],
                               capture_output=True, text=True, env=env)
            self.assertEqual(r.returncode, 1)
            self.assertEqual(subprocess.run(herramienta + ["bloqueo", "tomar", "qa:app", "--dueno", "a"],
                                            capture_output=True, env=env).returncode, 0)
            self.assertEqual(subprocess.run(herramienta + ["bloqueo", "tomar", "qa:app", "--dueno", "b"],
                                            capture_output=True, env=env).returncode, 3)
            self.assertEqual(subprocess.run(herramienta + ["bloqueo", "liberar", "qa:app", "--dueno", "a"],
                                            capture_output=True, env=env).returncode, 1)  # falta --salud


if __name__ == "__main__":
    unittest.main()
