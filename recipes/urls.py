from django.urls import path

from . import views

app_name = 'recipes'

urlpatterns = [
    path('', views.AccueilView.as_view(), name='home'),
    path('recettes/', views.RecetteListView.as_view(), name='recipe_list'),
    path('recettes/<int:pk>/', views.RecetteDetailView.as_view(), name='recipe_detail'),
    path('statistiques/', views.StatistiquesView.as_view(), name='stats'),
]