# SmartLogi — Smart Delivery Management System

Projet pédagogique de gestion des livraisons : clients expéditeurs,
destinataires, livreurs, zones, colis, preuves et historique. La deuxième
partie ajoute des comptes, JWT, autorisations par rôle, tests et Docker.
Aucun modèle LLM n'est installé dans le backend.

## Technologies et architecture

Python 3.12 (image Docker), FastAPI, Pydantic 2, pydantic-settings,
SQLAlchemy synchrone, PostgreSQL 16, Alembic, httpx, PyJWT,
pwdlib avec Argon2, Pytest, unittest.mock et pytest-cov.

Le monolithe est organisé par fonctionnalité :
`Router → Service → Repository → PostgreSQL`.
Les routeurs gèrent HTTP et les rôles ; les services appliquent les règles,
la propriété des ressources et les transactions ; les repositories exécutent
les requêtes ; les mappers construisent explicitement les réponses publiques.

```text
app/
  main.py
  core/                 # configuration, sécurité, exceptions, handlers
  database/             # Base et sessions SQLAlchemy
  modules/
    auth/               # model, schema, repository, service, mapper, router, dependencies
    clients/            # ClientExpediteur
    destinataires/
    livreurs/
    zones/
    colis/              # CRUD, filtres, cycle, preuve, suivi public
    historique/
    chatbot/            # client REST httpx, sans données réelles de colis
alembic/versions/       # migration initiale conservée + migration utilisateurs
scripts/seed_users.py
tests/
  conftest.py           # PostgreSQL dédié, migrations, transactions de test
  unit/                 # repositories et appels externes simulés
  integration/          # API et PostgreSQL réel, anciens tests Part 1 conservés
uploads/proofs/         # stockage local persistant, non exposé comme dossier web
Dockerfile
docker-compose.yml
.coveragerc
pytest.ini
```

Chaque module métier conserve `model.py`, `schema.py`, `repository.py`,
`service.py`, `mapper.py`, `router.py` et `__init__.py`.
Le dossier frontend préexistant est conservé mais n'est pas nécessaire à l'API.

## Installation et configuration (PowerShell)

Installer Docker Desktop et activer les conteneurs Linux. Pour travailler hors
Docker, installer aussi Python, puis depuis la racine :

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
# Seulement si .env n'existe pas : ne pas écraser votre configuration.
Copy-Item .env.example .env
```

Renseigner `.env`. Les valeurs `POSTGRES_USER`, `POSTGRES_PASSWORD`,
`POSTGRES_DB` doivent correspondre à `DATABASE_URL`. Dans Docker,
l'hôte PostgreSQL est `db`. Le volume nommé existant `postgres_data` est
conservé ; changer les variables ne change pas les identifiants d'un volume
PostgreSQL déjà initialisé.

`JWT_SECRET_KEY` est obligatoire : secret aléatoire de 32 caractères minimum,
jamais enregistré dans Git. Générer sa valeur puis la copier dans `.env` :

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

`JWT_ALGORITHM=HS256` et `ACCESS_TOKEN_EXPIRE_MINUTES=30`. Le placeholder
`CHANGE_...` est refusé au démarrage. `APP_ENV=development` autorise le seed.
Les mots de passe et les jetons ne doivent pas être ajoutés aux logs.

## Démarrer avec Docker

```powershell
docker compose config --quiet
docker compose up --build
```

API : http://localhost:8001 ; Swagger : http://localhost:8001/docs ;
OpenAPI : http://localhost:8001/openapi.json ; santé : `/health`.
L'API attend le healthcheck PostgreSQL puis exécute `alembic upgrade head`
avant Uvicorn. Le montage du projet conserve `uploads/proofs` sur l'hôte.
L'indisponibilité du LLM ne bloque pas le démarrage.

```powershell
docker compose exec api alembic current
docker compose exec api alembic upgrade head
```

Ne jamais supprimer les migrations ou les volumes pour mettre à jour le schéma.
Le downgrade de la nouvelle migration est vérifié uniquement sur la base de
test. Il supprime la table des utilisateurs : ne pas l'exécuter sur vos données.

Pour lancer Uvicorn localement, utiliser un PostgreSQL accessible et adapter
`$env:DATABASE_URL` à cet hôte avant migrations et démarrage :

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8001
```

## Authentification et JWT

Les chemins exacts requis sont disponibles, ainsi que leurs alias `/api/v1/auth/...` :

| Méthode | Chemin | Accès |
| --- | --- | --- |
| POST | `/auth/register` | Public, création d'un client uniquement |
| POST | `/auth/login` | Public, email et mot de passe |
| GET | `/auth/me` | Compte actif authentifié |

Inscription (`201`, ou `409` si email déjà enregistré) :

```json
{
  "nom": "Hari", "prenom": "Zakarya", "email": "zakarya@example.com",
  "telephone": "0600000000", "adresse": "Safi",
  "password": "ExamplePassword123!"
}
```

Les mots de passe d'inscription ont entre 12 et 128 caractères. Les emails sont
normalisés en minuscules. Le profil et le compte sont créés dans une même
transaction ; le rôle est imposé à `CLIENT_EXPEDITEUR`. Ajouter `role`,
`actif` ou un identifiant de profil à l'inscription produit `422`.

Connexion :

```json
{"email": "zakarya@example.com", "password": "ExamplePassword123!"}
```

Réponse : `{"access_token": "...", "token_type": "bearer"}`.
Argon2 stocke une empreinte irréversible du mot de passe. Le JWT est signé
avec HS256 ; il contient `sub` (ID en chaîne), `role` et `exp` (expiration UTC).
Il n'est pas chiffré : ne pas y placer de secret. Chaque requête vérifie sa
signature et son expiration puis recharge le compte actif en base.
Le rôle actuel de la base décide des permissions, même si le JWT est ancien.

Dans Swagger : appeler `/auth/login`, copier uniquement `access_token`, cliquer
**Authorize**, coller le jeton dans le champ HTTPBearer, puis **Authorize**.
Swagger ajoute `Authorization: Bearer ...`. Tester `/auth/me`, puis les routes
métier. Une requête sans jeton ou avec jeton invalide retourne `401` ; un rôle
ou propriétaire non autorisé retourne `403`. Autres codes : `404` ressource
absente, `409` conflit, `422` entrée invalide. Les règles de cycle Part 1
conservent leur réponse `400` pour une opération métier invalide.

## Permissions

| Opération | GESTIONNAIRE | LIVREUR | CLIENT_EXPEDITEUR |
| --- | --- | --- | --- |
| Gérer clients, destinataires, livreurs, zones | Oui | Non | Non |
| Créer un colis | Oui, client choisi | Non | Oui, profil authentifié imposé |
| Lire/rechercher/filtrer/trier/paginer les colis | Tous | Affectés uniquement | Propres colis uniquement |
| Lire suivi historique détaillé | Tous | Affectés uniquement | Propres colis uniquement |
| Modifier/supprimer une demande, affecter un livreur | Oui | Non | Non |
| Changer le statut, déposer une preuve | Oui | Affectés uniquement | Non |
| Suivi public minimal et chatbot | Public | Public | Public |

Les restrictions de propriétaire sont appliquées dans les services. Pour une
liste, les filtres d'identité sont imposés avant la pagination en base.
Les paramètres de requête ne peuvent pas élargir cet accès. L'ancien suivi
`/api/v1/colis/suivi/{numero_suivi}` demande maintenant un JWT et vérifie la
propriété. Aucun dossier contenant les preuves n'est exposé publiquement.
Un compte livreur/client exige un seul profil correspondant ; des contraintes
SQL interdisent les associations incohérentes et les liens en double.

## Comptes de développement

Dans `.env`, remplir les six variables `SEED_GESTIONNAIRE_EMAIL`,
`SEED_GESTIONNAIRE_PASSWORD`, `SEED_LIVREUR_EMAIL`, `SEED_LIVREUR_PASSWORD`,
`SEED_CLIENT_EXPEDITEUR_EMAIL`, `SEED_CLIENT_EXPEDITEUR_PASSWORD`.
Choisir trois emails différents et des mots de passe de 12 caractères minimum.
Après modification de `.env`, recréer le conteneur pour charger les valeurs :

```powershell
docker compose up -d api
docker compose exec api python -m scripts.seed_users
# Ou avec une DATABASE_URL accessible depuis Windows :
.\.venv\Scripts\python.exe -m scripts.seed_users
```

Le script crée les profils et une zone de démonstration si nécessaire.
Il est idempotent et conserve les comptes et mots de passe existants.
Un email existant avec un autre rôle est refusé. Il n'est jamais exécuté au
démarrage et refuse un environnement différent de `development`.

## Colis et cycle de livraison

Un gestionnaire crée les zones et destinataires nécessaires. Le client crée
ensuite sa demande avec leurs identifiants existants :

```json
{
  "description": "Livres", "poids": 2.5, "priorite": "normale",
  "ville_destination": "Casablanca", "id_destinataire": 1, "id_zone": 1
}
```

Route : `POST /api/v1/colis`. Un gestionnaire ajoute
`id_client_expediteur`. Pour un client connecté, l'ID du profil authentifié
est toujours utilisé, même si le corps fournit un autre ID.

Cycle strict : `créé → collecté → en stock → en transit → livré`.
La création et chaque transition ajoutent automatiquement un historique.
Le gestionnaire affecte un livreur de la même zone via
`PATCH /api/v1/colis/{id}/livreur` avec `{"id_livreur": 1}`.
Les transitions utilisent `PATCH /api/v1/colis/{id}/statut` avec
`{"statut": "collecté", "commentaire": "Collecte effectuée"}`.
Un livreur est obligatoire pour avancer. Une preuve est obligatoire pour
livrer : `POST /api/v1/colis/{id}/preuve`, champ multipart `file`, pendant
`en transit`. Formats PDF/JPG/PNG, signature contrôlée, limite 5 Mo.
Une demande peut être supprimée seulement si créée et non affectée.

Exemple de liste :
`GET /api/v1/colis?q=Livres&ville=Safi&priorite=normale&sort_by=id&order=desc&offset=0&limit=20`.
Les colonnes de tri sont validées ; `limit` est limité à 100.

## Suivi public

`GET /public/colis/{id}/statut`, sans authentification, renvoie uniquement :

```json
{
  "statut": "en transit",
  "derniere_mise_a_jour": "2026-12-24T10:00:00Z",
  "ville_destination": "Casablanca"
}
```

La date vient du dernier événement d'historique (date de création en repli
pour d'anciennes données sans événement). Aucun contact, adresse, livreur,
commentaire ou preuve ne figure dans cette réponse.

## Chatbot

`POST /api/v1/chatbot` reste public, corps `{"message": "Comment suivre mon colis ?"}`.
Configurer `LLM_URL`, `LLM_MODEL`, éventuellement `LLM_API_KEY` dans `.env`.
Le fichier optionnel `.env.chatbot` est aussi chargé par la commande Compose
standard ; `chatbot.env.example` fournit son format. Il surcharge les valeurs
de `.env` dans Compose. Les anciennes variables `LLM_BASE_URL` sont conservées
mais le module chatbot utilise l'URL REST complète `LLM_URL`.
Le service externe doit accepter le format OpenAI chat completions. Sur Docker
Desktop, `host.docker.internal` permet de joindre un serveur sur Windows.
Sans configuration ou en cas d'erreur REST, réponse contrôlée `503`.
Tous les appels LLM des tests sont simulés ; aucun modèle n'est téléchargé.

## Tests et couverture

Tests unitaires uniquement (sans PostgreSQL) :

Sous Windows, les fichiers temporaires utilisent un dossier unique dans
`.pytest_tmp/`, nettoyé en fin d'exécution. Cela évite les erreurs d'accès au
dossier partagé `Temp/pytest-of-zakar`. Le cache Pytest optionnel est désactivé
pour éviter les conflits de permissions avec les exécutions Docker.

```powershell
.\.venv\Scripts\python.exe -m pytest tests/unit -q
```

Tests d'intégration avec PostgreSQL dédié :

```powershell
docker compose --profile test up -d db_test
$env:TEST_DATABASE_URL = "postgresql+psycopg2://sdms_test_user:sdms_test_local@127.0.0.1:5433/sdms_test_db"
.\.venv\Scripts\python.exe -m pytest tests/integration -q
```

Ou tous les tests directement dans Docker, sans Python local :

```powershell
docker compose --profile test run --build --rm tests
```

La base `sdms_test_db` emploie son propre compte et un stockage temporaire,
distinct de `postgres_data`. La fixture refuse tout autre nom de base,
compte, hôte ou port et refuse une base portant le même nom que la base de
développement. Aucun test ne fait `drop_all`, `TRUNCATE` ou suppression du
volume. Alembic applique les migrations puis vérifie le downgrade/upgrade de
la nouvelle migration. Chaque test est isolé dans une transaction externe
annulée, même lorsque les services exécutent `commit`.
Les tests d'intégration échouent explicitement si `TEST_DATABASE_URL` manque.

Couverture de tous les fichiers `app/modules/*/service.py` :

```powershell
.\.venv\Scripts\python.exe -m pytest --cov --cov-report=term-missing --cov-report=html
Start-Process htmlcov/index.html
```

`.coveragerc` inclut tous les services, dont auth et chatbot, sans exclusion
de logique métier. La commande échoue si la couverture totale est inférieure
à 80 %. Le terminal affiche les lignes manquantes ; le rapport est dans
`htmlcov/index.html`. Les fichiers générés sont ignorés par Git.

## Audit Part 1 et vérification

Déjà présents : CRUD des cinq entités, création de colis, historique
automatique, affectation par zone, cycle strict, preuve obligatoire,
recherche, filtres, tri, pagination, chatbot httpx, exceptions globales,
logs, PostgreSQL, migration initiale et Swagger.

Manquaient : utilisateurs, Argon2/JWT, contrôle des rôles et propriétaires,
suivi public minimal, seed, base PostgreSQL de test, mesure de couverture,
migrations au démarrage et documentation. Ils sont ajoutés en conservant
les modules et règles Part 1. Les anciens tests API sont déplacés dans
`tests/integration` et utilisent désormais un JWT gestionnaire.

Vérification exécutée le 26 décembre 2026 dans Docker (Python 3.12,
PostgreSQL 16) : **90 tests réussis** (61 unitaires et 29 d'intégration),
**97,24 % de couverture des huit services**. Auth et chatbot : 100 % chacun.
Upgrade → downgrade → upgrade de la nouvelle migration vérifiés sur la base
de test. Build, démarrage Compose, connexion PostgreSQL, Swagger/OpenAPI,
authentification et RBAC vérifiés. `pip check` ne signale aucun conflit.
Les tests vérifient aussi l'idempotence du seed sur la base isolée.

Limites : un avertissement de dépréciation Starlette concernant TestClient/httpx,
sans échec ; aucun appel à un véritable LLM n'a été validé, car aucun modèle
externe n'est configuré. La réponse contrôlée `503` a été vérifiée en direct.
Les données et volumes existants sont conservés. Aucun commit n'est exécuté.
