from django.views.generic import ListView

from .models import Recette


class RecetteListView(ListView):
    model = Recette
    template_name = 'recipes/recipe_list.html'
    context_object_name = 'recettes'
    paginate_by = 10

    def get_queryset(self):
        return (
            Recette.objects
            .filter(publiee=True)
            .select_related('categorie')
        )