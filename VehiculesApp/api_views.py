from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from myproject.api_utils import enregistrer
from myproject.permissions import IsOwnerEntrepriseOrAdmin, IsTransporteur

from .models import Vehicule
from .serializers import VehiculeSerializer


class VehiculeViewSet(viewsets.ModelViewSet):
    """CRUD des véhicules.

    Lecture                    : tout utilisateur authentifié
    Création                   : transporteur, pour sa propre entreprise
    Modification / suppression : transporteur propriétaire, ou admin
    """
    queryset = Vehicule.objects.select_related('entreprise').order_by('immatriculation')
    serializer_class = VehiculeSerializer
    owner_field = 'entreprise'
    filterset_fields = ['type_vehicule', 'disponibilite', 'entreprise']
    search_fields = ['immatriculation']
    ordering_fields = ['immatriculation', 'capacite_kg', 'created_at']

    def get_permissions(self):
        if self.action == 'create':
            return [IsAuthenticated(), IsTransporteur()]
        if self.action in ('update', 'partial_update', 'destroy'):
            return [IsAuthenticated(), IsOwnerEntrepriseOrAdmin()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        enregistrer(serializer, entreprise=self.request.user.entreprise)

    def perform_update(self, serializer):
        enregistrer(serializer)