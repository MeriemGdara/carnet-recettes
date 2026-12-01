from django.conf import settings
from django.db import models

from recipes.models import Recette


class Commentaire(models.Model):
    utilisateur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='commentaires',
    )
    recette = models.ForeignKey(
        Recette,
        on_delete=models.CASCADE,
        related_name='commentaires',
    )
    contenu = models.TextField(max_length=1000)
    date = models.DateTimeField(auto_now_add=True)
    visible = models.BooleanField(default=True)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f"{self.utilisateur} sur {self.recette}"


class Favori(models.Model):
    utilisateur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='favoris',
    )
    recette = models.ForeignKey(
        Recette,
        on_delete=models.CASCADE,
        related_name='favoris',
    )
    date_ajout = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_ajout']
        constraints = [
            models.UniqueConstraint(
                fields=['utilisateur', 'recette'],
                name='favori_unique_par_utilisateur_et_recette',
            )
        ]

    def __str__(self):
        return f"{self.utilisateur} ♥ {self.recette}"