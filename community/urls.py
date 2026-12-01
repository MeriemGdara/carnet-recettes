from django.urls import path

from . import views

app_name = 'community'

urlpatterns = [
    path('recettes/<int:recette_pk>/commenter/', views.ajouter_commentaire, name='comment_add'),
    path('commentaires/<int:pk>/modifier/', views.CommentaireUpdateView.as_view(), name='comment_edit'),
    path('commentaires/<int:pk>/supprimer/', views.CommentaireDeleteView.as_view(), name='comment_delete'),
    
    path('recettes/<int:recette_pk>/favori/', views.basculer_favori, name='favorite_toggle'),
    path('favoris/', views.MesFavorisView.as_view(), name='favorite_list'),
]