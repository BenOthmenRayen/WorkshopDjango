from rest_framework import serializers

from .models import Vehicule


class VehiculeSerializer(serializers.ModelSerializer):
    entreprise_nom = serializers.CharField(source='entreprise.raison_sociale', read_only=True)

    class Meta:
        model = Vehicule
        fields = [
            'id', 'immatriculation', 'type_vehicule', 'capacite_kg', 'disponibilite',
            'entreprise', 'entreprise_nom', 'created_at', 'updated_at',
        ]
        # entreprise : déduite de l'utilisateur authentifié (perform_create)
        read_only_fields = ['entreprise', 'created_at', 'updated_at']