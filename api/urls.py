from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token

from . import views

router = DefaultRouter()
router.register(r'equipment', views.EquipmentViewSet)
router.register(r'experiments', views.ExperimentViewSet)
router.register(r'publications', views.PublicationViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('auth/', obtain_auth_token, name='api_token_auth'),
    path('auth/register/', views.UserRegistrationView.as_view(), name='api_register'),
    path('equipment/<int:pk>/availability/', 
         views.EquipmentAvailabilityView.as_view(), name='equipment_availability'),
]