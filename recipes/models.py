from django.db import models
from django.db.models.functions import Lower

class Categorie(models.Model):
    nom = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name = "catégorie"
        ordering = ['nom']

    def __str__(self):
        return self.nom


class Ingredient(models.Model):
    nom = models.CharField(max_length=100)

    class Meta:
        ordering = ['nom']
        constraints = [
            models.UniqueConstraint(
                Lower('nom'),
                name='ingredient_nom_unique_insensible_casse',
                violation_error_message="Cet ingrédient existe déjà.",
            )
        ]

    def save(self, *args, **kwargs):
        self.nom = self.nom.strip().capitalize()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nom
    
class Recette(models.Model):
    DIFFICULTES = [
        ('facile', 'Facile'),
        ('moyen', 'Moyen'),
        ('difficile', 'Difficile'),
    ]

    titre = models.CharField(max_length=200)
    description = models.TextField()
    temps_preparation = models.PositiveIntegerField(help_text="en minutes")
    temps_cuisson = models.PositiveIntegerField(default=0, help_text="en minutes")
    nb_personnes = models.PositiveIntegerField(default=4)
    difficulte = models.CharField(max_length=10, choices=DIFFICULTES, default='facile')
    photo = models.ImageField(upload_to='recettes/', blank=True, null=True)
    publiee = models.BooleanField(default=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    categorie = models.ForeignKey(
        Categorie, on_delete=models.PROTECT, related_name='recettes'
    )
    ingredients = models.ManyToManyField(
        Ingredient, through='RecetteIngredient', related_name='recettes'
    )

    class Meta:
        ordering = ['-date_creation']

    def __str__(self):
        return self.titre

    @property
    def temps_total(self):
        return self.temps_preparation + self.temps_cuisson

class RecetteIngredient(models.Model):
    UNITES = [
        ('g', 'g'),
        ('kg', 'kg'),
        ('ml', 'ml'),
        ('l', 'l'),
        ('cc', 'cuillère à café'),
        ('cs', 'cuillère à soupe'),
        ('piece', 'pièce(s)'),
        ('pincee', 'pincée'),
    ]

    recette = models.ForeignKey(
        Recette, on_delete=models.CASCADE, related_name='lignes_ingredients'
    )
    ingredient = models.ForeignKey(Ingredient, on_delete=models.PROTECT)
    quantite = models.DecimalField(max_digits=7, decimal_places=2)
    unite = models.CharField(max_length=10, choices=UNITES)

    class Meta:
        unique_together = ('recette', 'ingredient')

    def __str__(self):
        return f"{self.quantite} {self.unite} {self.ingredient}"

class Etape(models.Model):
    recette = models.ForeignKey(
        Recette, on_delete=models.CASCADE, related_name='etapes'
    )
    numero = models.PositiveIntegerField()
    description = models.TextField()

    class Meta:
        ordering = ['numero']
        unique_together = ('recette', 'numero')

    def __str__(self):
        return f"Étape {self.numero} - {self.recette}"