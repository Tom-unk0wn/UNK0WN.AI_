# UNK0WN.AI WEB — déploiement public

Cette édition est conçue pour être publiée sur Internet. Les visiteurs utilisent simplement une URL HTTPS depuis leur navigateur : aucune application à installer sur leur téléphone ou ordinateur.

## Déploiement recommandé : Render

Le dépôt contient `render.yaml` pour configurer automatiquement le service, son disque persistant et ses variables d'environnement.

1. Crée un compte Render.
2. Mets le dossier du projet dans un dépôt GitHub privé.
3. Dans Render, choisis **New > Blueprint** et connecte le dépôt.
4. Render détecte `render.yaml` et prépare le service web.
5. Dans les variables demandées, renseigne :
   - `OPENAI_API_KEY` : ta clé API fournisseur.
   - `OPENAI_CHAT_MODEL` : un identifiant de modèle disponible sur ton compte API.
   - `ADMIN_EMAIL` : l'adresse e-mail que tu utiliseras pour créer le premier compte administrateur.
6. Lance le déploiement. Render fournit une URL publique HTTPS du type `https://nom-du-service.onrender.com`.
7. Ouvre cette URL, crée ton compte avec l'adresse `ADMIN_EMAIL`, puis connecte-toi.

Le disque persistant Render conserve la base SQLite et les images générées lors des redémarrages et redéploiements. Le disque est un service payant chez Render ; vérifie le tarif affiché avant de confirmer.

## Variante Railway

1. Crée un projet Railway depuis ton dépôt GitHub.
2. Ajoute un volume persistant monté sur `/app/data`.
3. Configure les variables d'environnement :
   - `SECRET_KEY` : une longue valeur aléatoire.
   - `DATABASE_URL=sqlite:////app/data/unk0wn.db`
   - `UPLOAD_DIR=/app/data/uploads`
   - `OPENAI_API_KEY`
   - `OPENAI_CHAT_MODEL`
   - `OPENAI_IMAGE_MODEL=gpt-image-1`
   - `ALLOW_REGISTRATION=true` pendant la création des comptes.
   - `ADMIN_EMAIL` : ton e-mail administrateur.
   - `CODE_EXECUTION_ENABLED=false`
4. Déploie avec le Dockerfile inclus, puis active le domaine public dans les paramètres réseau Railway.

## Sécurité avant ouverture publique

- Garde le dépôt GitHub privé et ne publie jamais `.env`.
- Ne mets jamais ta clé API dans le code JavaScript ou dans le navigateur.
- Utilise une clé API dédiée avec limites de dépenses/alertes.
- Après création des comptes nécessaires, passe `ALLOW_REGISTRATION=false` pour fermer les nouvelles inscriptions.
- L'exécution de code est désactivée par défaut : ne l'active pas sur un hébergement partagé sans isolation et audit.
- Configure des sauvegardes régulières du volume.
- Pour une utilisation publique à grande échelle, remplace SQLite par PostgreSQL et ajoute une limitation de débit, une vérification e-mail, une récupération de compte et une politique de confidentialité.

## Variables indispensables

`OPENAI_CHAT_MODEL` doit être choisi parmi les modèles réellement accessibles dans ton compte API. Le nom du modèle dépend de l'accès du compte et n'est volontairement pas prérempli.

## Important

Je peux préparer les fichiers et te guider dans le déploiement, mais je ne peux pas créer ton compte d'hébergement, accepter ses conditions ou saisir tes secrets à ta place. Une fois le service déployé, l'URL publique fonctionnera depuis n'importe quel appareil connecté à Internet.
