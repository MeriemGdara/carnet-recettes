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

    # Catégories
    path('categories/', views.CategorieListView.as_view(), name='categorie_list'),
    path('categories/nouvelle/', views.CategorieCreateView.as_view(), name='categorie_create'),
    path('categories/<int:pk>/modifier/', views.CategorieUpdateView.as_view(), name='categorie_update'),
    path('categories/<int:pk>/supprimer/', views.CategorieDeleteView.as_view(), name='categorie_delete'),

    # Ingrédients
    path('ingredients/', views.IngredientListView.as_view(), name='ingredient_list'),
    path('ingredients/nouveau/', views.IngredientCreateView.as_view(), name='ingredient_create'),
    path('ingredients/<int:pk>/modifier/', views.IngredientUpdateView.as_view(), name='ingredient_update'),
    path('ingredients/<int:pk>/supprimer/', views.IngredientDeleteView.as_view(), name='ingredient_delete'),

]