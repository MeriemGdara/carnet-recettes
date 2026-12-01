from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views.decorators.http import require_POST
from django.views.generic import DeleteView, ListView, UpdateView

from recipes.models import Recette

from .forms import CommentaireForm
from .models import Commentaire, Favori


# ---------- Commentaires ----------

@login_required
@require_POST
def ajouter_commentaire(request, recette_pk):
    recette = get_object_or_404(Recette, pk=recette_pk, publiee=True)
    form = CommentaireForm(request.POST)
    if form.is_valid():
        commentaire = form.save(commit=False)
        commentaire.utilisateur = request.user
        commentaire.recette = recette
        commentaire.save()
        messages.success(request, "Votre commentaire a été ajouté.")
    else:
        messages.error(request, "Commentaire invalide : " + " ".join(form.errors['contenu']))
    return redirect('recipes:recipe_detail', pk=recette.pk)


class ProprietaireRequisMixin(LoginRequiredMixin, UserPassesTestMixin):
    """N'autorise que l'auteur du commentaire (RG4)."""

    def test_func(self):
        return self.get_object().utilisateur == self.request.user


class CommentaireUpdateView(ProprietaireRequisMixin, UpdateView):
    model = Commentaire
    form_class = CommentaireForm
    template_name = 'community/commentaire_form.html'

    def get_success_url(self):
        messages.success(self.request, "Commentaire modifié.")
        return reverse('recipes:recipe_detail', kwargs={'pk': self.object.recette_id})


class CommentaireDeleteView(ProprietaireRequisMixin, DeleteView):
    model = Commentaire
    template_name = 'community/commentaire_confirm_delete.html'

    def get_success_url(self):
        messages.success(self.request, "Commentaire supprimé.")
        return reverse('recipes:recipe_detail', kwargs={'pk': self.object.recette_id})