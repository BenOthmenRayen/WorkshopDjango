"""Outils communs aux ViewSets de l'API."""
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers


def enregistrer(serializer, **champs_serveur):
    """serializer.save(...) en transformant les erreurs du modèle en réponse 400.

    Nos modèles appellent self.full_clean() dans save() : une règle métier violée
    lève une ValidationError Django. Sans cette conversion, DRF renverrait une
    erreur 500 au lieu d'un 400 lisible par le client.
    """
    try:
        return serializer.save(**champs_serveur)
    except DjangoValidationError as e:
        detail = e.message_dict if hasattr(e, 'error_dict') else {'non_field_errors': e.messages}
        raise serializers.ValidationError(detail)