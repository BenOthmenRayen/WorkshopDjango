from rest_framework import viewsets

from .models import Entreprise
from .serializers import EntrepriseSerializer


class EntrepriseViewSet(viewsets.ReadOnlyModelViewSet):
    """GET /api/entreprises/ et GET /api/entreprises/{id}/ uniquement.

    Matrice des droits : lecture pour tout utilisateur authentifié
    (IsAuthenticated vient de DEFAULT_PERMISSION_CLASSES), création /
    modification / suppression non exposées.
    """
    queryset = Entreprise.objects.select_related('gerant').order_by('raison_sociale')
    serializer_class = EntrepriseSerializer
    filterset_fields = ['type_entreprise']
    search_fields = ['raison_sociale', 'matricule_fiscal']
    ordering_fields = ['raison_sociale', 'created_at']