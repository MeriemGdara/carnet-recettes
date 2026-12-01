from django.contrib import admin

from .models import Commentaire, Favori


@admin.register(Commentaire)
class CommentaireAdmin(admin.ModelAdmin):
    list_display = ('utilisateur', 'recette', 'extrait', 'date', 'visible')
    list_filter = ('visible', 'date')
    search_fields = ('contenu', 'utilisateur__username', 'recette__titre')
    list_editable = ('visible',)
    actions = ['masquer', 'afficher']

    @admin.display(description="Commentaire")
    def extrait(self, obj):
        return obj.contenu[:60] + ('...' if len(obj.contenu) > 60 else '')

    @admin.action(description="Masquer les commentaires sélectionnés")
    def masquer(self, request, queryset):
        nb = queryset.update(visible=False)
        self.message_user(request, f"{nb} commentaire(s) masqué(s).")

    @admin.action(description="Afficher les commentaires sélectionnés")
    def afficher(self, request, queryset):
        nb = queryset.update(visible=True)
        self.message_user(request, f"{nb} commentaire(s) affiché(s).")


@admin.register(Favori)
class FavoriAdmin(admin.ModelAdmin):
    list_display = ('utilisateur', 'recette', 'date_ajout')
    list_filter = ('date_ajout',)
    search_fields = ('utilisateur__username', 'recette__titre')