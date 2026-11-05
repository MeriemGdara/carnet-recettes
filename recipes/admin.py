from django.contrib import admin
from .models import Categorie, Ingredient, Recette, RecetteIngredient, Etape
# Register your models here.

#les inlines (ingrédients et étapes dans la page de la recette)
class RecetteIngredientInline(admin.TabularInline):
    model = RecetteIngredient
    extra = 3


class EtapeInline(admin.TabularInline):
    model = Etape
    extra = 3

#enregistrer les modèles
@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):
    list_display = ('nom', 'description')
    search_fields = ('nom',)


@admin.register(Ingredient)
class IngredientAdmin(admin.ModelAdmin):
    search_fields = ('nom',)


@admin.register(Recette)
class RecetteAdmin(admin.ModelAdmin):
    list_display = ('titre', 'categorie', 'difficulte', 'temps_total', 'publiee', 'date_creation')
    list_filter = ('categorie', 'difficulte', 'publiee')
    search_fields = ('titre', 'description')
    list_editable = ('publiee',)
    inlines = [RecetteIngredientInline, EtapeInline]