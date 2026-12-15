"""One assembly UI smoke case; reuse the approved unchanged-backend evidence."""
import hashlib
import json
import os
import subprocess
from pathlib import Path

import requests


def run(rec):
    repo = Path(__file__).resolve().parents[4]
    evidence = repo / "docs/validation/mvp/testing/iteration-1/evidence"
    url = "https://compass-dev.savemyidentity.org"
    observed = json.loads((evidence / "pilot-v3-observation.json").read_text(encoding="utf-8"))
    root = requests.get(url, timeout=30)
    logo = requests.get(url + "/static/assets/SMID_Logo.jpg", timeout=30)
    script = requests.get(url + "/static/assets/main-react-app.js", timeout=30)
    css = requests.get(url + "/static/assets/main-react-app.css", timeout=30)
    original = repo / "docs/public/logo/SMID_Logo.jpg"
    copied = repo / "modernization/internal-pilot-webchat/frontend/public/assets/SMID_Logo.jpg"
    digest = lambda data: hashlib.sha256(data).hexdigest()
    original_digest = digest(original.read_bytes())
    logo_equal = logo.status_code == 200 and original_digest == digest(logo.content) == digest(copied.read_bytes())
    direct = root.status_code == 200 and not root.headers.get("WWW-Authenticate")
    resources = script.status_code == css.status_code == 200
    spanish = all(text in script.text for text in ("Recuerda proteger tus datos personales.", "exclusivo para los miembros de Save My Identity", "Escribe tu mensaje aquí...", "El contenido generado por IA puede contener errores", "SMID Compass está preparando tu respuesta"))
    backend_path = "modernization/internal-pilot-webchat/app.py"
    prior_backend = subprocess.check_output(["git", "show", "baea049:" + backend_path], cwd=repo)
    backend_equal = prior_backend.replace(b"\r\n", b"\n") == (repo / backend_path).read_bytes().replace(b"\r\n", b"\n")
    previous = json.loads((evidence / "run-pilot.json").read_text(encoding="utf-8"))
    isolation = any(row["tc"] == "TC-WEB-04" and row["result"] == "PASS" for row in previous["rows"])
    logs = subprocess.run(["az", "containerapp", "logs", "show", "-g", "rg-smid-compass-dev", "-n", "smid-compass-chat-dev",
                           "--revision", "smid-compass-chat-dev--pilot-v3", "--type", "console", "--tail", "300", "--format", "json"],
                          capture_output=True, text=True, shell=os.name == "nt", timeout=60)
    needles = ["¿Cómo renuevo un pasaporte colombiano desde Alemania?", "¿Cómo renuevo un pasaporte venezolano desde Alemania?",
               "Lo siento, en este momento solo puedo ayudarte", "La renovación del pasaporte"]
    hits = sum(needle.casefold() in logs.stdout.casefold() for needle in needles)
    private_logs = logs.returncode == 0 and bool(logs.stdout.strip()) and hits == 0
    checks = dict(logo_byte_identical=logo_equal, direct_access=direct, js_css_loaded=resources, spanish_content=spanish,
                  backend_unchanged=backend_equal, inherited_cross_user_isolation=isolation, console_logs_without_test_content=private_logs)
    checks.update(observed["checks"])
    rec("TC-WEB-06", "Assembly UI smoke / Interfaz Asamblea", "FUN-001 PRV-002 PRV-003.1", "PASS" if all(checks.values()) else "FAIL",
        checks=checks, logo_sha256=original_digest, viewport=observed["viewport"], log_bytes=len(logs.stdout), content_hits=hits,
        reused_evidence="run-pilot.json TC-WEB-04; unchanged app.py from baea049",
        scope="Two synthetic UI requests separated by New conversation; no full integration suite, UAT, regression, RBAC or framework changes")
