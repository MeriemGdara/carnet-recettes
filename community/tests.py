from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from recipes.models import Categorie, Recette

from .models import Commentaire, Favori

User = get_user_model()


class CommunauteTestCase(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user('alice', password='MotDePasse123!')
        self.bob = User.objects.create_user('bob', password='MotDePasse123!')
        categorie = Categorie.objects.create(nom='Plat')
        self.recette = Recette.objects.create(
            titre='Salade composée', description='Test',
            temps_preparation=10, categorie=categorie,
        )


class CommentairesTests(CommunauteTestCase):
    def test_visiteur_ne_peut_pas_commenter(self):
        url = reverse('community:comment_add', args=[self.recette.pk])
        response = self.client.post(url, {'contenu': 'Bravo'})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Commentaire.objects.count(), 0)

    def test_utilisateur_connecte_peut_commenter(self):
        self.client.force_login(self.alice)
        url = reverse('community:comment_add', args=[self.recette.pk])
        self.client.post(url, {'contenu': 'Délicieux !'})
        commentaire = Commentaire.objects.get()
        self.assertEqual(commentaire.utilisateur, self.alice)
        self.assertEqual(commentaire.recette, self.recette)

    def test_commentaire_vide_refuse(self):
        self.client.force_login(self.alice)
        url = reverse('community:comment_add', args=[self.recette.pk])
        self.client.post(url, {'contenu': '   '})
        self.assertEqual(Commentaire.objects.count(), 0)

    def test_commentaire_masque_non_affiche(self):
        Commentaire.objects.create(
            utilisateur=self.alice, recette=self.recette,
            contenu='Contenu caché', visible=False,
        )
        response = self.client.get(
            reverse('recipes:recipe_detail', args=[self.recette.pk])
        )
        self.assertNotContains(response, 'Contenu caché')

    def test_un_autre_utilisateur_ne_peut_pas_modifier(self):
        commentaire = Commentaire.objects.create(
            utilisateur=self.alice, recette=self.recette, contenu='Mon avis'
        )
        self.client.force_login(self.bob)
        url = reverse('community:comment_edit', args=[commentaire.pk])
        self.assertEqual(self.client.get(url).status_code, 403)

    def test_un_autre_utilisateur_ne_peut_pas_supprimer(self):
        commentaire = Commentaire.objects.create(
            utilisateur=self.alice, recette=self.recette, contenu='Mon avis'
        )
        self.client.force_login(self.bob)
        url = reverse('community:comment_delete', args=[commentaire.pk])
        self.client.post(url)
        self.assertTrue(Commentaire.objects.filter(pk=commentaire.pk).exists())

    def test_auteur_peut_supprimer_son_commentaire(self):
        commentaire = Commentaire.objects.create(
            utilisateur=self.alice, recette=self.recette, contenu='Mon avis'
        )
        self.client.force_login(self.alice)
        url = reverse('community:comment_delete', args=[commentaire.pk])
        self.client.post(url)
        self.assertFalse(Commentaire.objects.filter(pk=commentaire.pk).exists())


class FavorisTests(CommunauteTestCase):
    def test_ajout_puis_retrait_d_un_favori(self):
        self.client.force_login(self.alice)
        url = reverse('community:favorite_toggle', args=[self.recette.pk])

        self.client.post(url)
        self.assertEqual(Favori.objects.filter(utilisateur=self.alice).count(), 1)

        self.client.post(url)
        self.assertEqual(Favori.objects.filter(utilisateur=self.alice).count(), 0)

    def test_favori_refuse_la_methode_get(self):
        self.client.force_login(self.alice)
        url = reverse('community:favorite_toggle', args=[self.recette.pk])
        self.assertEqual(self.client.get(url).status_code, 405)

    def test_visiteur_ne_peut_pas_ajouter_de_favori(self):
        url = reverse('community:favorite_toggle', args=[self.recette.pk])
        self.client.post(url)
        self.assertEqual(Favori.objects.count(), 0)

    def test_mes_favoris_ne_montre_que_les_siens(self):
        Favori.objects.create(utilisateur=self.alice, recette=self.recette)
        self.client.force_login(self.bob)
        response = self.client.get(reverse('community:favorite_list'))
        self.assertNotContains(response, 'Salade composée')

    def test_mes_favoris_necessite_une_connexion(self):
        response = self.client.get(reverse('community:favorite_list'))
        self.assertEqual(response.status_code, 302)