# 🍳 Carnet de Recettes

Application web de catalogue de recettes de cuisine, développée avec **Django**.
Projet réalisé dans le cadre de [nom du cours / établissement], [année].

## Fonctionnalités

**Visiteur**
- Consulter la liste paginée des recettes et le détail d'une recette
- Rechercher par nom ou par ingrédient, filtrer par catégorie et difficulté
- Créer un compte, se connecter

**Utilisateur connecté**
- Commenter une recette, modifier/supprimer ses propres commentaires
- Ajouter/retirer des recettes de ses favoris, consulter « Mes favoris »
- Se déconnecter

**Administrateur**
- Gérer recettes (avec ingrédients et étapes), catégories et ingrédients
- Publier/dépublier une recette, modérer les commentaires
- Consulter un tableau de bord de statistiques

## Architecture

Pattern **MVT** (Model – View – Template), organisé en 3 apps :

| App | Responsabilité |
| `accounts` | Inscription, connexion, déconnexion |
| `recipes` | Catalogue : catégories, ingrédients, recettes, étapes, recherche, statistiques |
| `community` | Commentaires et favoris |

## Base de données

Points clés : relation ManyToMany avec table intermédiaire (`RecetteIngredient`
porte la quantité et l'unité), contraintes d'unicité (favori, étape, ingrédient
insensible à la casse), protection des catégories utilisées.

## Installation

```bash
git clone [adresse du dépôt]
cd carnet_recettes

python -m venv venv
venv\Scripts\activate          # Linux/Mac : source venv/bin/activate

pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata fixtures/demo.json   # données de démonstration (facultatif)
python manage.py createsuperuser
python manage.py runserver
```

Site : http://127.0.0.1:8000/ · Administration : http://127.0.0.1:8000/admin/

## Tests

```bash
python manage.py test
```

## Sécurité

- Mots de passe hachés, protection CSRF sur tous les formulaires POST
- Contrôle d'accès : `LoginRequiredMixin`, `UserPassesTestMixin`, `is_staff`
- Seul l'auteur peut modifier/supprimer son commentaire
- Recettes brouillons inaccessibles (liste et détail)
- Redirection `next` validée, actions sensibles en POST uniquement

## Technologies

Python · Django · SQLite · Bootstrap 5 · Pillow

## Auteur

[Meriem Gdara]