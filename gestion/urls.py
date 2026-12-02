from django.urls import path

from . import views

app_name = 'gestion'

urlpatterns = [
    # Catalogue
    path('recettes/', views.GestionRecetteListView.as_view(), name='recette_list'),
    path('recettes/nouvelle/', views.RecetteCreateView.as_view(), name='recette_create'),
    path('recettes/<int:pk>/modifier/', views.RecetteUpdateView.as_view(), name='recette_update'),
    path('recettes/<int:pk>/supprimer/', views.RecetteDeleteView.as_view(), name='recette_delete'),
    path('recettes/<int:pk>/publier/', views.RecettePublicationView.as_view(), name='recette_publish'),

    # Modération
    path('commentaires/', views.ModerationListView.as_view(), name='comment_list'),
    path('commentaires/<int:pk>/visibilite/', views.CommentaireVisibiliteView.as_view(), name='comment_toggle'),
    path('commentaires/<int:pk>/supprimer/', views.CommentaireSuppressionView.as_view(), name='comment_delete'),
]