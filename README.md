# TransConnect — Workshop Django (PFW 2026-2027)

Plateforme de mise en relation entre **chargeurs** (qui publient des expéditions) et
**transporteurs** (qui proposent des offres avec leurs véhicules).

## Rendu — Workshop Sécurisation de l'API (Jalon 2)

Ce rapport présente la sécurisation de l'API REST TransConnect : authentification Basic, Session, Token et JWT, puis permissions par rôle et par propriétaire sur les expéditions, les véhicules et les offres.
Chaque test est illustré par la commande `curl` exécutée, une capture de la réponse (401, 403, 200, 201, 204) et son interprétation.

📄 **[Lire le rapport (PDF)](Rendu_Securisation_API_TransConnect.pdf)**

## Installation

```cmd
uv sync
copy .env.example .env
```

Remplir `.env` (jamais poussé sur GitHub) :

```
DJANGO_SECRET_KEY=<clé générée>
TEST_PASSWORD=<mot de passe des comptes de test>
```

Générer une clé :

```cmd
uv run python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"
```

Puis :

```cmd
uv run python manage.py migrate
uv run python manage.py creer_comptes_test
uv run python manage.py runserver
```

---

## API REST

### Flux d'une requête

```
Client (curl, mobile, ERP)
   │  GET /api/expeditions/   + en-tête Authorization
   ▼
urls.py ── DefaultRouter ──► ExpeditionViewSet (action = list)
   │
   ├─ 1. Authentification  (DEFAULT_AUTHENTICATION_CLASSES)  « qui es-tu ? »
   │        JWT → Token → Session → Basic          échec : 401 Unauthorized
   ├─ 2. Permissions       (get_permissions)                  « as-tu le droit ? »
   │        IsAuthenticated, IsChargeur, IsTransporteur  échec : 403 Forbidden
   ├─ 3. get_queryset()   + filtres / recherche / tri / pagination
   ├─ 4. get_object()     (retrieve/update/destroy) → has_object_permission
   │        IsOwnerEntrepriseOrAdmin                     échec : 403 Forbidden
   ├─ 5. Serializer        validation des données reçues     échec : 400 Bad Request
   │        perform_create : entreprise / transporteur = request.user.entreprise
   │        model.save()   : full_clean() (règles métier du modèle)
   ▼
Réponse JSON : 200 OK · 201 Created · 204 No Content
```

### Endpoints

| Ressource   | Liste / création         | Détail / modification / suppression | Autre |
|-------------|--------------------------|--------------------------------------|-------|
| Expédition  | `/api/expeditions/`      | `/api/expeditions/{id}/`             | `/api/expeditions/{id}/offres/` |
| Véhicule    | `/api/vehicules/`        | `/api/vehicules/{id}/`               | |
| Offre       | `/api/offres/`           | `/api/offres/{id}/`                  | |
| Entreprise  | `/api/entreprises/` (GET)| `/api/entreprises/{id}/` (GET)       | |

Filtres : `?statut=publiee`, `?ville_depart=Sousse`, `?search=EXP-26`, `?ordering=-created_at`, `?page=2`.

Authentification :

| Route                     | Rôle |
|---------------------------|------|
| `/api-auth/login/`        | Session (bouton *Log in* de la Browsable API) |
| `/api/auth/token/`        | Token DRF (`Authorization: Token <token>`) |
| `/api/auth/jwt/`          | JWT : paire `access` + `refresh` (`Authorization: Bearer <access>`) |
| `/api/auth/jwt/refresh/`  | JWT : nouveau jeton `access` à partir du `refresh` |

### Comptes de test

Créés par `uv run python manage.py creer_comptes_test` (mot de passe = `TEST_PASSWORD` du `.env`, jamais noté ici) :
`chargeur_a`, `chargeur_b`, `transporteur_a`, `transporteur_b`, `admin_a`.

---

## Sécurité

### Matrice des droits (appliquée)

| Ressource  | Lecture | Création | Modification / suppression |
|------------|---------|----------|----------------------------|
| Expedition | Tout utilisateur authentifié | Chargeur, pour sa propre entreprise (`IsChargeur`) | Chargeur propriétaire ou admin (`IsOwnerEntrepriseOrAdmin`) |
| Offre      | Transporteur : ses offres · Chargeur : offres reçues sur ses expéditions · Admin : tout (`get_queryset`) | Transporteur, pour sa propre entreprise, avec son véhicule (`IsTransporteur`) | Transporteur propriétaire ou admin (`owner_field = 'transporteur'`) |
| Vehicule   | Tout utilisateur authentifié | Transporteur, pour sa propre entreprise (`IsTransporteur`) | Transporteur propriétaire ou admin |
| Entreprise | Tout utilisateur authentifié | Non exposé (`ReadOnlyModelViewSet`) | Non exposé |

`/api/expeditions/{id}/offres/` est réservé au chargeur propriétaire de l'expédition ou à un admin.

Les champs d'appartenance ne viennent jamais du client : `entreprise` (Expédition, Véhicule)
et `transporteur` (Offre) sont en `read_only_fields` et fixés dans `perform_create`
à partir de `request.user.entreprise`.

### Workshop Sécurité — Partie A

**Trois failles observées avant la sécurisation (A1)**

1. Aucune authentification : un visiteur anonyme peut lire, créer et supprimer des expéditions.
2. Aucune autorisation : n'importe qui peut supprimer ou modifier la ressource d'une autre entreprise.
3. Le client choisit lui-même le champ `entreprise` dans le POST : il peut publier une expédition au nom de n'importe quelle entreprise.

**Matrice de tests 401 / 403 (A5)** — colonne « Observé » à remplir après les tests.

| # | Compte | Requête | Attendu | Observé |
|---|--------|---------|---------|---------|
| 1 | Anonyme | GET /api/expeditions/ | 401 | |
| 2 | Token invalide | GET avec `Authorization: Token abc` | 401 | |
| 3 | chargeur_a | GET /api/expeditions/ | 200 | |
| 4 | transporteur_a | POST /api/expeditions/ | 403 | |
| 5 | chargeur_a | POST valide | 201, entreprise = A | |
| 6 | chargeur_a | PATCH d'une expédition de chargeur_b | 403 | |
| 7 | chargeur_a | PATCH de sa propre expédition | 200 | |
| 8 | chargeur_a | DELETE de sa propre expédition | 204 | |
| 9 | admin_a | DELETE d'une expédition de test de chargeur_b | 204 | |
| 10 | transporteur_a | DELETE de n'importe quelle expédition | 403 | |

**Questions**

1. *Pourquoi le cas 1 renvoie 401 et le cas 4 renvoie 403 ?*
   Dans le cas 1, le serveur ne sait pas qui appelle : c'est un échec d'**authentification** (401).
   Dans le cas 4, transporteur_a est bien identifié, mais son rôle ne l'autorise pas à créer
   une expédition : c'est un échec d'**autorisation** (403).
2. *SessionAuthentication en premier ?*
   Un anonyme reçoit 403 au lieu de 401 : DRF utilise le premier authentifieur pour construire
   la réponse, et SessionAuthentication ne propose pas d'en-tête `WWW-Authenticate`, donc DRF
   ne peut pas répondre 401.
3. *Un chargeur peut-il changer le statut de son expédition (la déclarer « livrée ») ?*
   Ce n'est pas acceptable : le statut dépend du métier (acceptation d'une offre, livraison
   confirmée par le transporteur). Ici `statut` est en `read_only_fields` ; les changements
   de statut devraient passer par des actions dédiées (ex. `POST /api/expeditions/{id}/livrer/`)
   avec leurs propres permissions.

### Partie B — JWT

- Pourquoi ne jamais mettre d'information secrète dans un JWT ? Le payload est seulement encodé
  en base64, pas chiffré : n'importe qui possédant le jeton peut le lire. La signature empêche
  de le **modifier**, pas de le **lire**.
- Pourquoi un transporteur ne doit-il pas voir les offres de ses concurrents ? Il verrait
  leurs prix et leurs délais et pourrait sous-enchérir systématiquement : la mise en concurrence
  serait faussée et des données commerciales confidentielles seraient divulguées.

**Comparaison Token DRF / JWT**

| Critère | Token DRF | JWT (SimpleJWT) |
|---------|-----------|-----------------|
| Où est-il vérifié ? | En base de données (table `authtoken_token`) à chaque requête | Par la signature (SECRET_KEY), sans accès à la base |
| Durée de vie | Illimitée | Courte pour l'access (15 min), 1 jour pour le refresh |
| Comment le révoquer ? | Supprimer la ligne du token en base | Attendre l'expiration de l'access ; liste noire des refresh (non traitée ici) |
| Idéal pour… | Scripts internes, outils simples, un seul serveur | Applications mobiles, ERP, front-ends séparés, plusieurs serveurs |
