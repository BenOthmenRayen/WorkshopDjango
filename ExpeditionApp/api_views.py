from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from myproject.api_utils import enregistrer
from myproject.permissions import IsChargeur, IsOwnerEntrepriseOrAdmin
from OffreApp.serializers import OffreSerializer

from .models import Expedition
from .serializers import ExpeditionSerializer


class ExpeditionViewSet(viewsets.ModelViewSet):
    """CRUD des expéditions.

    Lecture                    : tout utilisateur authentifié
    Création                   : chargeur, pour sa propre entreprise
    Modification / suppression : chargeur propriétaire, ou admin
    /api/expeditions/{id}/offres/ : chargeur propriétaire, ou admin
    """
    queryset = Expedition.objects.select_related('entreprise').order_by('-created_at')
    serializer_class = ExpeditionSerializer
    owner_field = 'entreprise'  # lu par IsOwnerEntrepriseOrAdmin
    filterset_fields = ['statut', 'ville_depart', 'ville_arrive']
    search_fields = ['reference', 'ville_depart', 'ville_arrive', 'description']
    ordering_fields = ['created_at', 'date_souhaitée', 'poid_kg']

    def get_permissions(self):
        if self.action == 'create':
            return [IsAuthenticated(), IsChargeur()]
        if self.action in ('update', 'partial_update', 'destroy', 'offres'):
            return [IsAuthenticated(), IsOwnerEntrepriseOrAdmin()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        # Ne plus faire confiance au client : l'entreprise vient de request.user,
        # même si le corps de la requête contient "entreprise": <autre pk>
        enregistrer(
            serializer,
            entreprise=self.request.user.entreprise,
            statut='publiee',  # le default du modèle ('publiée') n'est pas dans les choices
        )

    def perform_update(self, serializer):
        enregistrer(serializer)

    @action(detail=True, methods=['get'])
    def offres(self, request, pk=None):
        """Offres reçues sur l'expédition : elles révèlent les prix des concurrents."""
        expedition = self.get_object()  # déclenche has_object_permission
        offres = (
            expedition.offre_set
            .select_related('transporteur', 'vehicule', 'expedition')
            .order_by('prix')
        )
        return Response(OffreSerializer(offres, many=True, context={'request': request}).data)