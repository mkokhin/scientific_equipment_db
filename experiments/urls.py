from django.urls import path
from . import views

app_name = 'experiments'

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('', views.experiment_list, name='list'),
    path('create/', views.experiment_create, name='create'),
    path('<int:pk>/', views.experiment_detail, name='detail'),
    path('<int:pk>/update/', views.experiment_update, name='update'),
    path('<int:pk>/update-status/', views.experiment_update_status, name='update_status'),
    path('<int:pk>/add-comment/', views.experiment_add_comment, name='add_comment'),
    path('export/excel/', views.export_experiments_excel, name='export_excel'),
]