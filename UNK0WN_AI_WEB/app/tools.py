import ast
import re
import subprocess
import tempfile
from pathlib import Path
from app.config import settings
from app.ai import answer

def code_review(code: str, language: str) -> str:
    notes = []
    if language.lower() == "python":
        try:
            ast.parse(code)
            notes.append("Syntaxe Python : analyse AST réussie.")
        except SyntaxError as exc:
            notes.append(f"Erreur de syntaxe ligne {exc.lineno}: {exc.msg}")
    patterns = [
        (r"\beval\s*\(", "eval() détecté : évite l'exécution dynamique non maîtrisée."),
        (r"\bexec\s*\(", "exec() détecté : isole tout code dynamique."),
        (r"verify\s*=\s*False", "Vérification TLS désactivée."),
        (r"shell\s*=\s*True", "shell=True détecté : risque d'injection de commandes."),
        (r"(api[_-]?key|password|secret)\s*=\s*['\"][^'\"]+", "Possible secret codé en dur."),
    ]
    for pattern, message in patterns:
        if re.search(pattern, code, re.I):
            notes.append(message)
    if not notes:
        notes.append("Aucun problème évident détecté par les contrôles statiques.")
    notes.append("Analyse heuristique : elle ne remplace pas un audit complet.")
    return "\n".join(f"• {n}" for n in notes)

def automation_plan(task: str) -> str:
    return answer([{"role": "user", "content":
        "Construis un plan d'automatisation prudent pour cette tâche : " + task +
        "\nDonne les étapes, outils nécessaires, permissions minimales, risques, tests, retour arrière "
        "et les moments où demander une validation humaine. Ne prétends pas exécuter la tâche."}])

def run_python_in_docker(code: str) -> dict:
    if not settings.code_execution_enabled:
        raise RuntimeError("Exécution désactivée. Active CODE_EXECUTION_ENABLED uniquement si Docker est isolé et maîtrisé.")
    cmd = [
        "docker", "run", "--rm", "-i", "--network=none",
        "--memory=128m", "--cpus=0.5", "--pids-limit=32",
        "--read-only", "--tmpfs=/tmp:rw,noexec,nosuid,size=8m",
        "--cap-drop=ALL", "--security-opt=no-new-privileges",
        "--user=65534:65534", settings.sandbox_image,
        "python", "-I", "-c", code,
    ]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=settings.sandbox_timeout_seconds)
        return {"stdout": p.stdout[-12000:], "stderr": p.stderr[-12000:], "exit_code": p.returncode}
    except subprocess.TimeoutExpired:
        return {"stdout": "", "stderr": "Temps maximal dépassé.", "exit_code": 124}
    except FileNotFoundError as exc:
        raise RuntimeError("Docker CLI introuvable sur le serveur.") from exc
