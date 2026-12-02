"""Permissions de l'API TransConnect (Workshop Sécurisation de l'API).

Authentification = « qui es-tu ? »            -> échec : 401 Unauthorized
Autorisation     = « as-tu le droit de ... ? » -> échec : 403 Forbidden
"""
from rest_framework import permissions


def get_entreprise(user):
    """Entreprise gérée par l'utilisateur (related_name='entreprise'), ou None.

    getattr(..., None) : un utilisateur sans entreprise n'a pas l'attribut,
    on obtient None au lieu d'une exception RelatedObjectDoesNotExist.
    """
    return getattr(user, 'entreprise', None)


def get_role(user):
    """Rôle métier de l'utilisateur : 'admin', 'chargeur', 'transporteur' ou ''.

    - Le champ s'appelle `roles` dans notre modèle Utilisateur, et la valeur admin
      est enregistrée avec un espace (' admin') : on fait donc un .strip().
    - IsAdminUser de DRF teste is_staff, pas notre champ : on teste nous-mêmes.
    - L'inscription ne demande pas le rôle (il vaut 'chargeur' par défaut). Pour qu'un
      transporteur inscrit par le site soit bien reconnu, le type de son entreprise
      fait foi quand il en a une.
    """
    if not (user and user.is_authenticated):
        return ''
    role = (getattr(user, 'roles', '') or '').strip()
    if user.is_superuser or role == 'admin':
        return 'admin'
    entreprise = get_entreprise(user)
    if entreprise is not None:
        return entreprise.type_entreprise
    return role


def is_admin(user):
    return get_role(user) == 'admin'


class IsChargeur(permissions.BasePermission):
    """Autorise uniquement un chargeur qui a déjà créé son entreprise."""
    message = "Réservé aux chargeurs (avec une entreprise de type chargeur)."

    def has_permission(self, request, view):
        return get_role(request.user) == 'chargeur' and get_entreprise(request.user) is not None


class IsTransporteur(permissions.BasePermission):
    """Autorise uniquement un transporteur qui a déjà créé son entreprise."""
    message = "Réservé aux transporteurs (avec une entreprise de type transporteur)."

    def has_permission(self, request, view):
        return get_role(request.user) == 'transporteur' and get_entreprise(request.user) is not None


class IsOwnerEntrepriseOrAdmin(permissions.BasePermission):
    """Accès à un objet réservé à l'entreprise propriétaire (ou à un admin).

    Le champ propriétaire n'a pas le même nom partout :
      - Expedition, Vehicule : `entreprise`
      - Offre                : `transporteur`
    La vue l'indique avec l'attribut `owner_field` (défaut : 'entreprise'),
    ce qui évite de dupliquer la permission.
    has_object_permission est appelée automatiquement par self.get_object().
    """
    message = "Vous n'êtes pas propriétaire de cette ressource."

    def has_object_permission(self, request, view, obj):
        if is_admin(request.user):
            return True
        entreprise = get_entreprise(request.user)
        if entreprise is None:
            return False
        owner_field = getattr(view, 'owner_field', 'entreprise')
        return getattr(obj, f'{owner_field}_id') == entreprise.pk