from django import forms

from .models import Commentaire


class CommentaireForm(forms.ModelForm):
    class Meta:
        model = Commentaire
        fields = ('contenu',)
        widgets = {
            'contenu': forms.Textarea(attrs={
                'rows': 3,
                'class': 'form-control',
                'placeholder': 'Votre commentaire...',
            }),
        }
        labels = {'contenu': ''}

    def clean_contenu(self):
        contenu = self.cleaned_data['contenu'].strip()
        if not contenu:
            raise forms.ValidationError("Le commentaire ne peut pas être vide.")
        if len(contenu) > 1000:
            raise forms.ValidationError("Maximum 1000 caractères.")
        return contenu