from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from myproject.api_utils import enregistrer
from myproject.permissions import IsOwnerEntrepriseOrAdmin, IsTransporteur, get_entreprise, get_role

from .models import Offre
from .serializers import OffreSerializer


class OffreViewSet(viewsets.ModelViewSet):
    """CRUD des offres.

    Lecture                    : transporteur -> ses offres ; chargeur -> offres reçues
                                 sur ses expéditions ; admin -> tout
    Création                   : transporteur, pour sa propre entreprise, avec son véhicule
    Modification / suppression : transporteur propriétaire, ou admin
    """
    serializer_class = OffreSerializer
    owner_field = 'transporteur'  # pour Offre, le propriétaire s'appelle transporteur
    filterset_fields = ['statut', 'expedition', 'vehicule']
    ordering_fields = ['prix', 'delai_jours', 'created_at']

    def get_queryset(self):
        user = self.request.user
        queryset = (
            Offre.objects
            .select_related('expedition', 'transporteur', 'vehicule')
            .order_by('-created_at')
        )
        role = get_role(user)
        entreprise = get_entreprise(user)
        if role == 'admin':
            return queryset
        if entreprise is None:
            return queryset.none()
        if role == 'transporteur':
            return queryset.filter(transporteur=entreprise)
        if role == 'chargeur':
            return queryset.filter(expedition__entreprise=entreprise)
        return queryset.none()

    def get_permissions(self):
        if self.action == 'create':
            return [IsAuthenticated(), IsTransporteur()]
        if self.action in ('update', 'partial_update', 'destroy'):
            return [IsAuthenticated(), IsOwnerEntrepriseOrAdmin()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        enregistrer(serializer, transporteur=self.request.user.entreprise)

    def perform_update(self, serializer):
        enregistrer(serializer)