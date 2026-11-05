from django.urls import path

from . import views

app_name = 'recipes'

urlpatterns = [
    path('', views.RecetteListView.as_view(), name='recipe_list'),
]