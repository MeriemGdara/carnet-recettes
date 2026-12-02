from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from community.models import Commentaire
from recipes.models import Recette

from .forms import EtapeFormSet, IngredientFormSet, RecetteForm
from .mixins import StaffRequiredMixin


def compter_lignes(formset):
    """Nombre de lignes remplies et non supprimées d'un formset validé."""
    return sum(
        1 for f in formset.forms
        if f.cleaned_data and not f.cleaned_data.get('DELETE')
    )


# ---------- Option 1 : gérer le catalogue ----------

class GestionRecetteListView(StaffRequiredMixin, ListView):
    template_name = 'gestion/recette_list.html'
    context_object_name = 'recettes'
    paginate_by = 10

    def get_queryset(self):
        # Contrairement au site public, on affiche aussi les brouillons
        return Recette.objects.select_related('categorie')


class RecetteEditMixin(StaffRequiredMixin):
    model = Recette
    form_class = RecetteForm
    template_name = 'gestion/recette_form.html'
    success_url = reverse_lazy('gestion:recette_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        data = self.request.POST or None
        files = self.request.FILES or None
        context['ingredients_formset'] = IngredientFormSet(
            data, files, instance=self.object)
        context['etapes_formset'] = EtapeFormSet(
            data, files, instance=self.object)
        return context

    def form_valid(self, form):
        context = self.get_context_data(form=form)
        ingredients = context['ingredients_formset']
        etapes = context['etapes_formset']

        if not (ingredients.is_valid() and etapes.is_valid()):
            return self.form_invalid(form)

        # RG5 : une recette publiée a au moins un ingrédient et une étape
        if form.cleaned_data['publiee'] and (
            compter_lignes(ingredients) == 0 or compter_lignes(etapes) == 0
        ):
            form.add_error(
                'publiee',
                "Une recette publiée doit avoir au moins un ingrédient et une étape.",
            )
            return self.form_invalid(form)

        with transaction.atomic():
            self.object = form.save()
            ingredients.instance = self.object
            ingredients.save()
            etapes.instance = self.object
            etapes.save()

        messages.success(self.request, "Recette enregistrée.")
        return redirect(self.get_success_url())


class RecetteCreateView(RecetteEditMixin, CreateView):
    pass


class RecetteUpdateView(RecetteEditMixin, UpdateView):
    pass


class RecetteDeleteView(StaffRequiredMixin, DeleteView):
    model = Recette
    template_name = 'gestion/recette_confirm_delete.html'
    success_url = reverse_lazy('gestion:recette_list')

    def form_valid(self, form):
        messages.success(self.request, "Recette supprimée.")
        return super().form_valid(form)


class RecettePublicationView(StaffRequiredMixin, View):
    """Publie ou dépublie une recette (RF17)."""
    http_method_names = ['post']

    def post(self, request, pk):
        recette = get_object_or_404(Recette, pk=pk)
        if not recette.publiee and not (
            recette.lignes_ingredients.exists() and recette.etapes.exists()
        ):
            messages.error(
                request, "Impossible de publier : ingrédient ou étape manquant.")
        else:
            recette.publiee = not recette.publiee
            recette.save(update_fields=['publiee'])
            messages.success(
                request,
                "Recette publiée." if recette.publiee else "Recette dépubliée.")
        return redirect('gestion:recette_list')


# ---------- Option 2 : modérer les commentaires ----------

class ModerationListView(StaffRequiredMixin, ListView):
    template_name = 'gestion/commentaire_list.html'
    context_object_name = 'commentaires'
    paginate_by = 15

    def get_queryset(self):
        queryset = Commentaire.objects.select_related('utilisateur', 'recette')
        statut = self.request.GET.get('statut')
        if statut == 'visibles':
            queryset = queryset.filter(visible=True)
        elif statut == 'masques':
            queryset = queryset.filter(visible=False)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        statut = self.request.GET.get('statut', '')
        context['statut'] = statut if statut in ('visibles', 'masques') else ''
        return context


class CommentaireVisibiliteView(StaffRequiredMixin, View):
    """Masque ou réaffiche un commentaire."""
    http_method_names = ['post']

    def post(self, request, pk):
        commentaire = get_object_or_404(Commentaire, pk=pk)
        commentaire.visible = not commentaire.visible
        commentaire.save(update_fields=['visible'])
        messages.success(
            request,
            "Commentaire affiché." if commentaire.visible else "Commentaire masqué.")
        return redirect(request.POST.get('next') or 'gestion:comment_list')


class CommentaireSuppressionView(StaffRequiredMixin, View):
    http_method_names = ['post']

    def post(self, request, pk):
        get_object_or_404(Commentaire, pk=pk).delete()
        messages.success(request, "Commentaire supprimé.")
        return redirect('gestion:comment_list')