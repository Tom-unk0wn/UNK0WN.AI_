# UNK0WN.AI V3 — Personal AI Workspace

Une application web FastAPI avec authentification, historique persistant, mémoire explicite, chat IA, génération et analyse d'images, revue de code, exécution Python optionnelle en conteneur Docker isolé et planification d'automatisations.

## 1. Prérequis
- Python 3.11+
- Une clé API OpenAI et un modèle activé sur ton compte
- Docker uniquement si tu souhaites activer l'exécution de code

## 2. Installation locale

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS / Linux
source .venv/bin/activate
pip install -r requirements.txt
```

Copie `.env.example` vers `.env`, puis renseigne :
- `SECRET_KEY` : secret aléatoire long
- `OPENAI_API_KEY` : ta clé API, conservée côté serveur
- `OPENAI_CHAT_MODEL` : identifiant d'un modèle réellement disponible dans ton compte
- `OPENAI_IMAGE_MODEL` : modèle image autorisé sur ton compte

Lance :

```bash
uvicorn app.main:app --reload
```

Puis ouvre http://127.0.0.1:8000. Documentation API : http://127.0.0.1:8000/docs

## 3. Docker Compose

```bash
cp .env.example .env
# Configure les secrets dans .env avant le lancement
docker compose up --build -d
```

## 4. Fonctions
- Comptes utilisateur, hachage Argon2 et jetons JWT.
- Conversations persistantes, séparées par utilisateur.
- Mémoire longue durée explicite : consulter, ajouter et supprimer.
- Chat multi-tour alimenté par l'API OpenAI.
- Génération d'images et analyse d'images.
- Revue statique de code.
- Exécution Python facultative dans un conteneur sans réseau, sans capacités Linux, avec limites mémoire/CPU/processus et délai.
- Planificateur d'automatisations : prépare un plan, mais n'effectue pas d'action externe.
- Endpoint d'administration minimal. Définis `ADMIN_EMAIL` avant l'inscription du compte administrateur.

## 5. Exécution de code : avertissement
Par défaut `CODE_EXECUTION_ENABLED=false`. L'activation exige Docker sur le serveur. Même avec les restrictions du conteneur, l'exécution de code arbitraire est une fonction sensible : ne l'active que sur une machine dédiée, mise à jour et isolée. Ne monte aucun dossier sensible dans le conteneur. L'image doit être disponible localement ou téléchargeable par l'administrateur.

## 6. Avant mise en production
- HTTPS obligatoire derrière un reverse proxy.
- `SECRET_KEY` fort et unique ; protège `.env`.
- Ferme les inscriptions après création des comptes nécessaires (`ALLOW_REGISTRATION=false`).
- Ajoute limitation de débit distribuée, vérification e-mail, récupération de compte et migrations Alembic.
- Ajoute sauvegardes chiffrées, politique de conservation et suppression des images.
- Remplace SQLite par PostgreSQL pour une installation multi-utilisateur à charge.
- Configure les quotas et budgets de l'API fournisseur.
- Vérifie les modèles réellement accessibles dans ton compte : ils varient selon le compte et l'offre.

## Arborescence

```text
app/
  main.py        API FastAPI
  ai.py          appels IA
  config.py      configuration .env
  database.py    SQLAlchemy
  models.py      schéma de données
  schemas.py     validation des entrées
  security.py    Argon2 + JWT
  deps.py        authentification
  tools.py       revue, agent planner, sandbox
  static/
    index.html
    style.css
    app.js
tests/
```

## Limites assumées
Ce projet est un socle applicatif avancé, pas un service SaaS prêt à exposer sans audit. Il ne dispose pas encore de paiement, d'interface multi-tenant avancée, de recherche web dédiée, d'intégrations tierces connectées, de migrations DB, ni d'automatisations externes actives.


## Déploiement sur Internet
Consulte [`DEPLOYMENT_WEB.md`](DEPLOYMENT_WEB.md) pour publier l'application avec une URL HTTPS sur Render ou Railway, sans installation sur les appareils des utilisateurs.
