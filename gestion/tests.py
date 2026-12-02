from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from community.models import Commentaire
from recipes.models import Categorie, Etape, Ingredient, Recette, RecetteIngredient

User = get_user_model()


class GestionTestCase(TestCase):
    def setUp(self):
        self.staff = User.objects.create_user('chef', password='MotDePasse123!', is_staff=True)
        self.alice = User.objects.create_user('alice', password='MotDePasse123!')
        self.categorie = Categorie.objects.create(nom='Plat')
        self.ingredient = Ingredient.objects.create(nom='Tomate')
        self.recette = Recette.objects.create(
            titre='Salade', description='Test', temps_preparation=10,
            categorie=self.categorie, publiee=False,
        )

    def donnees_recette(self, publiee=True, avec_lignes=True):
        data = {
            'titre': 'Soupe', 'description': 'Chaude', 'categorie': self.categorie.pk,
            'temps_preparation': 10, 'temps_cuisson': 20, 'nb_personnes': 4,
            'difficulte': 'facile',
            'lignes_ingredients-TOTAL_FORMS': 1, 'lignes_ingredients-INITIAL_FORMS': 0,
            'lignes_ingredients-MIN_NUM_FORMS': 0, 'lignes_ingredients-MAX_NUM_FORMS': 1000,
            'etapes-TOTAL_FORMS': 1, 'etapes-INITIAL_FORMS': 0,
            'etapes-MIN_NUM_FORMS': 0, 'etapes-MAX_NUM_FORMS': 1000,
        }
        if publiee:
            data['publiee'] = 'on'
        if avec_lignes:
            data.update({
                'lignes_ingredients-0-ingredient': self.ingredient.pk,
                'lignes_ingredients-0-quantite': '2',
                'lignes_ingredients-0-unite': 'piece',
                'etapes-0-numero': 1,
                'etapes-0-description': 'Mélanger',
            })
        return data


class AccesTests(GestionTestCase):
    def test_visiteur_redirige(self):
        response = self.client.get(reverse('gestion:recette_list'))
        self.assertEqual(response.status_code, 302)

    def test_utilisateur_normal_refuse(self):
        self.client.force_login(self.alice)
        for nom in ('gestion:recette_list', 'gestion:comment_list'):
            self.assertEqual(self.client.get(reverse(nom)).status_code, 403)

    def test_staff_autorise_et_voit_les_brouillons(self):
        self.client.force_login(self.staff)
        response = self.client.get(reverse('gestion:recette_list'))
        self.assertContains(response, 'Salade')


class CatalogueTests(GestionTestCase):
    def setUp(self):
        super().setUp()
        self.client.force_login(self.staff)

    def test_creation_complete(self):
        self.client.post(reverse('gestion:recette_create'), self.donnees_recette())
        recette = Recette.objects.get(titre='Soupe')
        self.assertEqual(recette.lignes_ingredients.count(), 1)
        self.assertEqual(recette.etapes.count(), 1)

    def test_publication_sans_ingredient_refusee(self):
        self.client.post(
            reverse('gestion:recette_create'),
            self.donnees_recette(avec_lignes=False),
        )
        self.assertFalse(Recette.objects.filter(titre='Soupe').exists())

    def test_publier_une_recette_incomplete_refuse(self):
        self.client.post(reverse('gestion:recette_publish', args=[self.recette.pk]))
        self.recette.refresh_from_db()
        self.assertFalse(self.recette.publiee)

    def test_publier_une_recette_complete(self):
        RecetteIngredient.objects.create(
            recette=self.recette, ingredient=self.ingredient, quantite=1, unite='g')
        Etape.objects.create(recette=self.recette, numero=1, description='Go')
        self.client.post(reverse('gestion:recette_publish', args=[self.recette.pk]))
        self.recette.refresh_from_db()
        self.assertTrue(self.recette.publiee)

    def test_suppression(self):
        self.client.post(reverse('gestion:recette_delete', args=[self.recette.pk]))
        self.assertFalse(Recette.objects.filter(pk=self.recette.pk).exists())


class ModerationTests(GestionTestCase):
    def setUp(self):
        super().setUp()
        self.commentaire = Commentaire.objects.create(
            utilisateur=self.alice, recette=self.recette, contenu='Texte')

    def test_staff_masque_puis_reaffiche(self):
        self.client.force_login(self.staff)
        url = reverse('gestion:comment_toggle', args=[self.commentaire.pk])
        self.client.post(url)
        self.commentaire.refresh_from_db()
        self.assertFalse(self.commentaire.visible)
        self.client.post(url)
        self.commentaire.refresh_from_db()
        self.assertTrue(self.commentaire.visible)

    def test_utilisateur_normal_ne_peut_pas_moderer(self):
        self.client.force_login(self.alice)
        url = reverse('gestion:comment_toggle', args=[self.commentaire.pk])
        self.assertEqual(self.client.post(url).status_code, 403)
        self.commentaire.refresh_from_db()
        self.assertTrue(self.commentaire.visible)

    def test_staff_supprime(self):
        self.client.force_login(self.staff)
        self.client.post(reverse('gestion:comment_delete', args=[self.commentaire.pk]))
        self.assertEqual(Commentaire.objects.count(), 0)

    def test_filtre_masques(self):
        Commentaire.objects.create(
            utilisateur=self.alice, recette=self.recette,
            contenu='Caché', visible=False)
        self.client.force_login(self.staff)
        response = self.client.get(reverse('gestion:comment_list'), {'statut': 'masques'})
        self.assertContains(response, 'Caché')
        self.assertNotContains(response, 'Texte')

class ReferentielTests(GestionTestCase):
    def test_acces_reserve_au_staff(self):
        self.client.force_login(self.alice)
        for nom in ('gestion:categorie_list', 'gestion:ingredient_list'):
            self.assertEqual(self.client.get(reverse(nom)).status_code, 403)

    def test_creation_ingredient_normalise_le_nom(self):
        self.client.force_login(self.staff)
        self.client.post(reverse('gestion:ingredient_create'), {'nom': '  farine '})
        self.assertTrue(Ingredient.objects.filter(nom='Farine').exists())

    def test_doublon_ingredient_insensible_a_la_casse(self):
        self.client.force_login(self.staff)
        response = self.client.post(
            reverse('gestion:ingredient_create'), {'nom': 'tomate'})
        self.assertContains(response, 'existe déjà')
        self.assertEqual(Ingredient.objects.count(), 1)

    def test_modifier_sans_changer_le_nom_est_accepte(self):
        self.client.force_login(self.staff)
        url = reverse('gestion:ingredient_update', args=[self.ingredient.pk])
        response = self.client.post(url, {'nom': 'Tomate'})
        self.assertEqual(response.status_code, 302)

    def test_categorie_utilisee_ne_peut_pas_etre_supprimee(self):
        self.client.force_login(self.staff)
        url = reverse('gestion:categorie_delete', args=[self.categorie.pk])
        self.client.post(url)
        self.assertTrue(Categorie.objects.filter(pk=self.categorie.pk).exists())

    def test_categorie_inutilisee_peut_etre_supprimee(self):
        vide = Categorie.objects.create(nom='Boisson')
        self.client.force_login(self.staff)
        self.client.post(reverse('gestion:categorie_delete', args=[vide.pk]))
        self.assertFalse(Categorie.objects.filter(pk=vide.pk).exists())

    def test_ingredient_utilise_ne_peut_pas_etre_supprime(self):
        RecetteIngredient.objects.create(
            recette=self.recette, ingredient=self.ingredient, quantite=1, unite='g')
        self.client.force_login(self.staff)
        self.client.post(reverse('gestion:ingredient_delete', args=[self.ingredient.pk]))
        self.assertTrue(Ingredient.objects.filter(pk=self.ingredient.pk).exists())

    def test_recherche(self):
        Ingredient.objects.create(nom='Sucre')
        self.client.force_login(self.staff)
        response = self.client.get(reverse('gestion:ingredient_list'), {'q': 'suc'})
        self.assertContains(response, 'Sucre')
        self.assertNotContains(response, 'Tomate')