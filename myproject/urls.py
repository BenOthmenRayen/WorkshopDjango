"""
URL configuration for myproject project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
"""
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView
from rest_framework.authtoken.views import obtain_auth_token
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from EntrepriseApp.api_views import EntrepriseViewSet
from EntrepriseApp.views import InscriptionView
from ExpeditionApp.api_views import ExpeditionViewSet
from OffreApp.api_views import OffreViewSet
from VehiculesApp.api_views import VehiculeViewSet

# Le router génère les routes de chaque ViewSet :
#   /api/expeditions/        GET (list)  POST (create)
#   /api/expeditions/{id}/   GET (retrieve)  PUT (update)  PATCH (partial_update)  DELETE (destroy)
router = DefaultRouter()
router.register('expeditions', ExpeditionViewSet, basename='api-expedition')
router.register('vehicules', VehiculeViewSet, basename='api-vehicule')
router.register('offres', OffreViewSet, basename='api-offre')
router.register('entreprises', EntrepriseViewSet, basename='api-entreprise')

urlpatterns = [ 
    path('', RedirectView.as_view(pattern_name='expeditions:liste', permanent=False), name='home'),
    path('admin/', admin.site.urls),
    path('comptes/inscription/', InscriptionView.as_view(), name='inscription'),
    # login (comptes/login/), logout (comptes/logout/), password_change... : routes sans app_name
    path('comptes/', include('django.contrib.auth.urls')),
    path('expeditions/', include('ExpeditionApp.urls')),
    path('vehicules/', include('VehiculesApp.urls')),
    path('offres/', include('OffreApp.urls')),
    path('entreprises/', include('EntrepriseApp.urls')),

    # --- API REST ---
    path('api/', include(router.urls)),
    path('api-auth/', include('rest_framework.urls')),            # Session : bouton Log in de la Browsable API
    path('api/auth/token/', obtain_auth_token),                   # Token DRF
    path('api/auth/jwt/', TokenObtainPairView.as_view()),         # JWT : paire access + refresh
    path('api/auth/jwt/refresh/', TokenRefreshView.as_view()),    # JWT : nouveau jeton access
]