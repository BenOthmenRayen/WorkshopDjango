from rest_framework import serializers

from .models import Expedition


class ExpeditionSerializer(serializers.ModelSerializer):
    # Noms « propres » côté API, reliés aux champs du modèle par source=
    ville_arrivee = serializers.CharField(source='ville_arrive', max_length=20)
    poids_kg = serializers.DecimalField(source='poid_kg', max_digits=10, decimal_places=2)
    date_souhaitee = serializers.DateTimeField(source='date_souhaitée')
    entreprise_nom = serializers.CharField(source='entreprise.raison_sociale', read_only=True)

    class Meta:
        model = Expedition
        fields = [
            'id', 'reference', 'ville_depart', 'ville_arrivee', 'poids_kg',
            'date_souhaitee', 'description', 'statut',
            'entreprise', 'entreprise_nom', 'created_at', 'updated_at',
        ]
        # entreprise : déduite de l'utilisateur authentifié (perform_create), jamais du client
        # statut     : géré par le métier (acceptation d'une offre...), jamais modifié à la main
        # reference  : générée par save() au format EXP-AA-NNNNN
        read_only_fields = ['reference', 'statut', 'entreprise', 'created_at', 'updated_at']