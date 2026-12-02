from rest_framework import serializers

from ExpeditionApp.models import Expedition
from myproject.permissions import get_entreprise, is_admin

from .models import Offre


class OffreSerializer(serializers.ModelSerializer):
    expedition = serializers.PrimaryKeyRelatedField(queryset=Expedition.objects.filter(statut='publiee'))
    expedition_reference = serializers.CharField(source='expedition.reference', read_only=True)
    transporteur_nom = serializers.CharField(source='transporteur.raison_sociale', read_only=True)

    class Meta:
        model = Offre
        fields = [
            'id', 'expedition', 'expedition_reference', 'vehicule', 'prix', 'delai_jours',
            'statut', 'transporteur', 'transporteur_nom',
            'date_proposition', 'created_at', 'updated_at',
        ]
        # transporteur : déduit de l'utilisateur authentifié (perform_create)
        # statut       : 'proposee' à la création ; l'acceptation n'est pas traitée ici
        read_only_fields = ['statut', 'transporteur', 'date_proposition', 'created_at', 'updated_at']

    def validate_vehicule(self, vehicule):
        """Le véhicule doit appartenir au transporteur connecté.

        On ne compare plus deux champs envoyés par le client : on compare
        vehicule.entreprise à l'entreprise de request.user.
        """
        request = self.context.get('request')
        user = getattr(request, 'user', None)
        if user is None or is_admin(user):
            return vehicule
        if vehicule.entreprise_id != getattr(get_entreprise(user), 'pk', None):
            raise serializers.ValidationError("Ce véhicule n'appartient pas à votre entreprise.")
        return vehicule

    def validate_expedition(self, expedition):
        # En modification, l'expédition visée ne change plus
        if self.instance is not None and expedition.pk != self.instance.expedition_id:
            raise serializers.ValidationError("On ne peut pas déplacer une offre vers une autre expédition.")
        return expedition