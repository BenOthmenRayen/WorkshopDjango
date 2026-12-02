from rest_framework import serializers

from .models import Entreprise


class EntrepriseSerializer(serializers.ModelSerializer):
    # On expose le nom du gérant, jamais ses données de compte (mot de passe, droits...)
    gerant = serializers.CharField(source='gerant.username', read_only=True)

    class Meta:
        model = Entreprise
        fields = [
            'id', 'raison_sociale', 'matricule_fiscal', 'type_entreprise',
            'adresse', 'gerant', 'created_at', 'updated_at',
        ]