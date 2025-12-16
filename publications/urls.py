from django.urls import path
from . import views

app_name = 'publications'

urlpatterns = [
    path('', views.publication_list, name='list'),
    path('create/', views.publication_create, name='create'),
    path('<int:pk>/', views.publication_detail, name='detail'),
    path('<int:pk>/update/', views.publication_update, name='update'),
    path('<int:pk>/delete/', views.publication_delete, name='delete'),
    path('export/excel/', views.export_publications_excel, name='export_excel'),
]