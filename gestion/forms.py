from django import forms
from django.forms import BaseInlineFormSet, inlineformset_factory

from recipes.models import Categorie, Etape, Ingredient, Recette, RecetteIngredient

class BootstrapFormMixin:
    """Ajoute les classes Bootstrap à tous les champs."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs['class'] = 'form-check-input'
            elif isinstance(widget, forms.Select):
                widget.attrs['class'] = 'form-select'
            elif not isinstance(widget, forms.HiddenInput):
                widget.attrs['class'] = 'form-control'


class RecetteForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Recette
        fields = (
            'titre', 'description', 'categorie', 'temps_preparation',
            'temps_cuisson', 'nb_personnes', 'difficulte', 'photo', 'publiee',
        )
        widgets = {'description': forms.Textarea(attrs={'rows': 4})}


class LigneIngredientForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = RecetteIngredient
        fields = ('ingredient', 'quantite', 'unite')


class EtapeForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Etape
        fields = ('numero', 'description')
        widgets = {'description': forms.Textarea(attrs={'rows': 2})}


class SansDoublonFormSet(BaseInlineFormSet):
    """Refuse deux lignes avec la même valeur dans `champ_unique`."""
    champ_unique = None
    message = "Doublon détecté."

    def clean(self):
        super().clean()
        if any(self.errors):
            return
        vues = []
        for form in self.forms:
            if not form.cleaned_data or form.cleaned_data.get('DELETE'):
                continue
            valeur = form.cleaned_data.get(self.champ_unique)
            if valeur in vues:
                raise forms.ValidationError(self.message)
            vues.append(valeur)


class IngredientsBaseFormSet(SansDoublonFormSet):
    champ_unique = 'ingredient'
    message = "Un ingrédient ne peut apparaître qu'une seule fois."


class EtapesBaseFormSet(SansDoublonFormSet):
    champ_unique = 'numero'
    message = "Deux étapes ne peuvent pas avoir le même numéro."


IngredientFormSet = inlineformset_factory(
    Recette, RecetteIngredient, form=LigneIngredientForm,
    formset=IngredientsBaseFormSet, extra=1, can_delete=True,
)
EtapeFormSet = inlineformset_factory(
    Recette, Etape, form=EtapeForm,
    formset=EtapesBaseFormSet, extra=1, can_delete=True,
)

class NomUniqueMixin:
    """Refuse un nom déjà pris, sans tenir compte de la casse."""
    message_doublon = "Cet élément existe déjà."

    def clean_nom(self):
        nom = self.cleaned_data['nom'].strip()
        doublons = (
            self._meta.model.objects
            .filter(nom__iexact=nom)
            .exclude(pk=self.instance.pk)
        )
        if doublons.exists():
            raise forms.ValidationError(self.message_doublon)
        return nom


class CategorieForm(NomUniqueMixin, BootstrapFormMixin, forms.ModelForm):
    message_doublon = "Cette catégorie existe déjà."

    class Meta:
        model = Categorie
        fields = ('nom', 'description')
        widgets = {'description': forms.Textarea(attrs={'rows': 3})}


class IngredientForm(NomUniqueMixin, BootstrapFormMixin, forms.ModelForm):
    message_doublon = "Cet ingrédient existe déjà."

    class Meta:
        model = Ingredient
        fields = ('nom',)