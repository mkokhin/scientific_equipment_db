from django.urls import path
from . import views

app_name = 'equipment'

urlpatterns = [
    path('', views.equipment_list, name='list'),
    path('create/', views.equipment_create, name='create'),
    path('<int:pk>/', views.equipment_detail, name='detail'),
    path('<int:pk>/update/', views.equipment_update, name='update'),
    path('<int:pk>/delete/', views.equipment_delete, name='delete'),
    path('search/', views.equipment_search, name='search'),
    path('<int:equipment_pk>/maintenance/create/', 
         views.maintenance_log_create, name='maintenance_create'),
]