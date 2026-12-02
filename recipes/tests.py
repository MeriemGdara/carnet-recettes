from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from django.test import TestCase
from django.urls import reverse

from .models import Categorie, Ingredient, Recette, RecetteIngredient

User = get_user_model()


def creer_recette(titre, categorie, publiee=True):
    return Recette.objects.create(
        titre=titre,
        description="Description de test",
        temps_preparation=20,
        temps_cuisson=30,
        categorie=categorie,
        publiee=publiee,
    )


class ModelesTests(TestCase):
    def setUp(self):
        self.categorie = Categorie.objects.create(nom='Dessert')
        self.recette = creer_recette('Tarte', self.categorie)

    def test_temps_total(self):
        self.assertEqual(self.recette.temps_total, 50)

    def test_nom_ingredient_normalise(self):
        ingredient = Ingredient.objects.create(nom='  farine ')
        self.assertEqual(ingredient.nom, 'Farine')

    def test_ingredient_doublon_insensible_a_la_casse(self):
        Ingredient.objects.create(nom='Sucre')
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Ingredient.objects.create(nom='sucre')

    def test_categorie_avec_recettes_ne_peut_pas_etre_supprimee(self):
        with self.assertRaises(ProtectedError):
            self.categorie.delete()


class VuesCatalogueTests(TestCase):
    def setUp(self):
        categorie = Categorie.objects.create(nom='Plat')
        self.publiee = creer_recette('Salade composée', categorie)
        self.brouillon = creer_recette('Gâteau secret', categorie, publiee=False)

        tomate = Ingredient.objects.create(nom='Tomate')
        cerise = Ingredient.objects.create(nom='Tomate cerise')
        for ingredient in (tomate, cerise):
            RecetteIngredient.objects.create(
                recette=self.publiee, ingredient=ingredient,
                quantite=2, unite='piece',
            )

    def test_liste_affiche_uniquement_les_recettes_publiees(self):
        response = self.client.get(reverse('recipes:recipe_list'))
        self.assertContains(response, 'Salade composée')
        self.assertNotContains(response, 'Gâteau secret')

    def test_detail_recette_publiee(self):
        response = self.client.get(
            reverse('recipes:recipe_detail', args=[self.publiee.pk])
        )
        self.assertEqual(response.status_code, 200)

    def test_detail_brouillon_renvoie_404(self):
        response = self.client.get(
            reverse('recipes:recipe_detail', args=[self.brouillon.pk])
        )
        self.assertEqual(response.status_code, 404)

    def test_recherche_par_ingredient_insensible_a_la_casse(self):
        response = self.client.get(reverse('recipes:recipe_list'), {'q': 'TOMATE'})
        self.assertContains(response, 'Salade composée')

    def test_recherche_sans_resultat(self):
        response = self.client.get(reverse('recipes:recipe_list'), {'q': 'chocolat'})
        self.assertNotContains(response, 'Salade composée')

    def test_recherche_ne_renvoie_pas_de_doublon(self):
        # Les deux ingrédients de la recette contiennent "tomate"
        response = self.client.get(reverse('recipes:recipe_list'), {'q': 'tomate'})
        self.assertEqual(len(response.context['recettes']), 1)

    def test_valeurs_de_filtre_invalides_sont_ignorees(self):
        response = self.client.get(
            reverse('recipes:recipe_list'),
            {'categorie': 'abc', 'difficulte': 'zzz'},
        )
        self.assertEqual(response.status_code, 200)


class StatistiquesTests(TestCase):
    def setUp(self):
        self.url = reverse('recipes:stats')

    def test_visiteur_redirige_vers_la_connexion(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)

    def test_utilisateur_normal_refuse(self):
        user = User.objects.create_user('alice', password='MotDePasse123!')
        self.client.force_login(user)
        self.assertEqual(self.client.get(self.url).status_code, 403)

    def test_staff_autorise(self):
        admin = User.objects.create_user(
            'chef', password='MotDePasse123!', is_staff=True
        )
        self.client.force_login(admin)
        self.assertEqual(self.client.get(self.url).status_code, 200)
class AccueilTests(TestCase):
    def test_accueil_accessible_a_tous(self):
        response = self.client.get(reverse('recipes:home'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'recipes/accueil.html')

    def test_catalogue_est_sur_son_adresse(self):
        self.assertEqual(reverse('recipes:recipe_list'), '/recettes/')