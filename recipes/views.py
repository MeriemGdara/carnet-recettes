from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Count, Q
from django.views.generic import DetailView, ListView, TemplateView

from community.forms import CommentaireForm
from community.models import Commentaire, Favori

from .models import Categorie, Recette

class RecetteListView(ListView):
    model = Recette
    template_name = 'recipes/recipe_list.html'
    context_object_name = 'recettes'
    paginate_by = 9

    def get_queryset(self):
        queryset = (
            Recette.objects
            .filter(publiee=True)
            .select_related('categorie')
        )

        q = self.request.GET.get('q', '').strip()
        categorie = self.request.GET.get('categorie', '')
        difficulte = self.request.GET.get('difficulte', '')

        if q:
            queryset = queryset.filter(
                Q(titre__icontains=q) | Q(ingredients__nom__icontains=q)
            ).distinct()

        if categorie.isdigit():
            queryset = queryset.filter(categorie_id=categorie)

        if difficulte in dict(Recette.DIFFICULTES):
            queryset = queryset.filter(difficulte=difficulte)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Categorie.objects.all()
        context['difficultes'] = Recette.DIFFICULTES
        context['q'] = self.request.GET.get('q', '')
        context['categorie_active'] = self.request.GET.get('categorie', '')
        context['difficulte_active'] = self.request.GET.get('difficulte', '')

        # Paramètres de recherche sans "page", pour la pagination
        params = self.request.GET.copy()
        params.pop('page', None)
        context['query_string'] = params.urlencode()
        return context
class AccueilView(TemplateView):
    template_name = 'recipes/accueil.html'
    
class RecetteDetailView(DetailView):
    model = Recette
    template_name = 'recipes/recipe_detail.html'
    context_object_name = 'recette'

    def get_queryset(self):
        return (
            Recette.objects
            .filter(publiee=True)
            .select_related('categorie')
            .prefetch_related('lignes_ingredients__ingredient', 'etapes')
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['commentaires'] = (
            self.object.commentaires
            .filter(visible=True)
            .select_related('utilisateur')
        )
        context['comment_form'] = CommentaireForm()
        context['est_favori'] = (
            self.request.user.is_authenticated
            and Favori.objects.filter(
                utilisateur=self.request.user, recette=self.object
            ).exists()
        )
        return context

class StatistiquesView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    template_name = 'recipes/statistiques.html'

    def test_func(self):
        return self.request.user.is_staff

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        recettes = Recette.objects.filter(publiee=True)

        context['top_favoris'] = (
            recettes
            .annotate(nb_favoris=Count('favoris'))
            .filter(nb_favoris__gt=0)
            .order_by('-nb_favoris')[:5]
        )
        context['top_commentees'] = (
            recettes
            .annotate(nb_commentaires=Count(
                'commentaires', filter=Q(commentaires__visible=True)
            ))
            .filter(nb_commentaires__gt=0)
            .order_by('-nb_commentaires')[:5]
        )
        context['categories'] = (
            Categorie.objects
            .annotate(nb_recettes=Count('recettes'))
            .order_by('-nb_recettes')
        )
        context['totaux'] = [
            ('Recettes publiées', recettes.count()),
            ('Utilisateurs', get_user_model().objects.count()),
            ('Commentaires', Commentaire.objects.filter(visible=True).count()),
            ('Favoris', Favori.objects.count()),
        ]
        return context
    