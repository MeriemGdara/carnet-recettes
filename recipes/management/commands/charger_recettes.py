"""Charge des recettes tunisiennes de démonstration.

Utilisation :  python manage.py charger_recettes

La commande est sûre à relancer : une recette dont le titre existe déjà
est ignorée, et les catégories / ingrédients existants sont réutilisés.
"""
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from recipes.models import Categorie, Etape, Ingredient, Recette, RecetteIngredient

# (titre, catégorie, difficulté, préparation, cuisson, personnes, description,
#  [(ingrédient, quantité, unité)], [étapes])
RECETTES = [
    # ---------------- Entrées ----------------
    (
        "Fricassés tunisiens", "Entrée", "moyen", 40, 10, 8,
        "Petits pains frits à la pâte moelleuse, garnis de thon, d'œuf dur, "
        "de pommes de terre, d'olives et de harissa.",
        [("Farine", 500, "g"), ("Levure boulangère", 10, "g"), ("Sucre", 1, "cc"),
         ("Sel", 1, "cc"), ("Eau", 300, "ml"), ("Huile de friture", 500, "ml"),
         ("Thon", 200, "g"), ("Œuf", 3, "piece"), ("Pomme de terre", 2, "piece"),
         ("Olives", 50, "g"), ("Harissa", 1, "cs"), ("Câpres", 1, "cs")],
        ["Mélanger la farine, la levure, le sucre, le sel et l'eau tiède, puis pétrir 10 minutes.",
         "Laisser lever la pâte 1 heure, puis former de petites boules ovales.",
         "Frire les boules dans l'huile chaude jusqu'à ce qu'elles soient dorées et gonflées.",
         "Préparer la garniture : œufs durs et pommes de terre cuites en rondelles, thon émietté, olives et câpres.",
         "Ouvrir chaque pain, tartiner de harissa, garnir et servir aussitôt."],
    ),
    (
        "Chorba frik", "Entrée", "moyen", 20, 60, 6,
        "Soupe tunisienne à l'agneau et au blé vert concassé, parfumée à la "
        "coriandre et relevée d'un trait de citron.",
        [("Agneau", 400, "g"), ("Frik", 100, "g"), ("Oignon", 1, "piece"),
         ("Concentré de tomate", 2, "cs"), ("Pois chiches", 100, "g"),
         ("Coriandre fraîche", 2, "cs"), ("Huile d'olive", 3, "cs"),
         ("Paprika", 1, "cc"), ("Sel", 1, "cc"), ("Poivre noir", 1, "cc"),
         ("Citron", 1, "piece"), ("Eau", 1500, "ml")],
        ["Faire revenir l'oignon haché et l'agneau en morceaux dans l'huile d'olive.",
         "Ajouter le concentré de tomate, le paprika, le sel et le poivre, puis mélanger 2 minutes.",
         "Verser l'eau et ajouter les pois chiches, puis cuire 30 minutes à couvert.",
         "Incorporer le frik rincé et cuire encore 25 minutes à feu doux.",
         "Parsemer de coriandre et servir avec un quartier de citron."],
    ),
    (
        "Salade de carottes à la harissa", "Entrée", "facile", 15, 15, 4,
        "Carottes cuites à l'ail, au cumin et à la harissa, assaisonnées au "
        "citron : une salade tiède ou froide très parfumée.",
        [("Carotte", 500, "g"), ("Ail", 2, "piece"), ("Harissa", 1, "cc"),
         ("Cumin moulu", 1, "cc"), ("Huile d'olive", 2, "cs"),
         ("Jus de citron", 2, "cs"), ("Persil", 1, "cs"), ("Sel", 1, "pincee")],
        ["Éplucher les carottes, les couper en rondelles et les cuire 15 minutes à l'eau salée.",
         "Les égoutter, puis les écraser grossièrement avec l'ail.",
         "Ajouter la harissa, le cumin, le citron et l'huile d'olive, puis mélanger.",
         "Parsemer de persil haché et servir tiède ou frais."],
    ),
    # ---------------- Plats principaux ----------------
    (
        "Couscous au poulet", "Plat principal", "moyen", 30, 75, 6,
        "Semoule vapeur servie avec du poulet mijoté, des légumes et des pois "
        "chiches dans une sauce relevée à la harissa.",
        [("Semoule de couscous", 500, "g"), ("Poulet", 800, "g"), ("Oignon", 2, "piece"),
         ("Carotte", 3, "piece"), ("Courgette", 2, "piece"), ("Pois chiches", 200, "g"),
         ("Concentré de tomate", 2, "cs"), ("Harissa", 1, "cs"),
         ("Huile d'olive", 4, "cs"), ("Sel", 2, "cc"), ("Poivre noir", 1, "cc"),
         ("Curcuma", 1, "cc")],
        ["Faire revenir l'oignon émincé et le poulet dans l'huile d'olive jusqu'à coloration.",
         "Ajouter le concentré de tomate, la harissa, le curcuma, le sel et le poivre, puis couvrir d'eau.",
         "Cuire 30 minutes, puis ajouter les carottes et les pois chiches, et 20 minutes plus tard les courgettes.",
         "Humidifier la semoule avec un peu d'eau salée, puis la cuire à la vapeur au-dessus de la sauce 20 minutes.",
         "Dresser la semoule, le poulet et les légumes, et servir la sauce à part."],
    ),
    (
        "Lablabi", "Plat principal", "facile", 15, 60, 4,
        "Soupe de pois chiches à l'ail et au cumin, servie sur du pain rassis "
        "avec un œuf et du thon.",
        [("Pois chiches", 250, "g"), ("Ail", 4, "piece"), ("Cumin moulu", 2, "cc"),
         ("Harissa", 2, "cs"), ("Huile d'olive", 4, "cs"), ("Citron", 1, "piece"),
         ("Pain rassis", 4, "piece"), ("Œuf", 4, "piece"), ("Thon", 100, "g"),
         ("Câpres", 1, "cs"), ("Sel", 1, "cc")],
        ["Cuire les pois chiches (trempés la veille) dans l'eau salée jusqu'à ce qu'ils soient tendres.",
         "Ajouter l'ail écrasé, le cumin et la harissa, puis laisser mijoter 10 minutes.",
         "Émietter le pain dans les bols et verser le bouillon chaud avec les pois chiches.",
         "Garnir d'un œuf, de thon, de câpres, de citron et d'un filet d'huile d'olive."],
    ),
    (
        "Ojja merguez", "Plat principal", "facile", 10, 25, 4,
        "Sauce tomate épicée aux merguez et aux œufs, cuite dans une seule poêle.",
        [("Merguez", 400, "g"), ("Tomate", 6, "piece"), ("Poivron vert", 2, "piece"),
         ("Ail", 3, "piece"), ("Harissa", 1, "cs"), ("Œuf", 4, "piece"),
         ("Huile d'olive", 3, "cs"), ("Cumin moulu", 1, "cc"), ("Sel", 1, "cc")],
        ["Faire revenir l'ail et les poivrons émincés dans l'huile d'olive.",
         "Ajouter les tomates en dés, la harissa, le cumin et le sel, puis cuire 15 minutes.",
         "Ajouter les merguez coupées en morceaux et cuire 5 minutes.",
         "Casser les œufs sur la sauce, couvrir et cuire 3 à 5 minutes."],
    ),
    (
        "Chakchouka", "Plat principal", "facile", 10, 20, 4,
        "Poêlée de poivrons et de tomates épicés, où l'on fait pocher des œufs.",
        [("Œuf", 4, "piece"), ("Poivron vert", 2, "piece"), ("Tomate", 4, "piece"),
         ("Oignon", 1, "piece"), ("Ail", 2, "piece"), ("Huile d'olive", 3, "cs"),
         ("Paprika", 1, "cc"), ("Cumin moulu", 1, "cc"), ("Sel", 1, "cc")],
        ["Faire revenir l'oignon et les poivrons émincés dans l'huile pendant 5 minutes.",
         "Ajouter l'ail, les tomates en dés, le paprika, le cumin et le sel, puis laisser réduire 10 minutes.",
         "Faire quatre creux dans la sauce et y casser les œufs.",
         "Couvrir et cuire 3 à 5 minutes, puis servir avec du pain."],
    ),
    (
        "Kamounia", "Plat principal", "moyen", 15, 100, 4,
        "Ragoût de bœuf mijoté longuement au cumin, à l'ail et au paprika, "
        "à la sauce épaisse et parfumée.",
        [("Bœuf", 600, "g"), ("Oignon", 2, "piece"), ("Ail", 3, "piece"),
         ("Cumin moulu", 2, "cc"), ("Paprika", 1, "cc"),
         ("Concentré de tomate", 1, "cs"), ("Huile d'olive", 3, "cs"),
         ("Sel", 1, "cc"), ("Eau", 500, "ml")],
        ["Faire revenir l'oignon émincé dans l'huile d'olive, puis ajouter la viande coupée en cubes.",
         "Ajouter l'ail écrasé, le cumin, le paprika, le concentré de tomate et le sel.",
         "Verser l'eau, couvrir et laisser mijoter 1 h 30 à feu doux.",
         "Rectifier l'assaisonnement et servir avec du pain ou du riz."],
    ),
    (
        "Poisson à la chermoula", "Plat principal", "moyen", 20, 25, 4,
        "Filets de poisson marinés dans une chermoula d'ail, de coriandre et de "
        "cumin, puis cuits au four.",
        [("Poisson blanc", 800, "g"), ("Ail", 4, "piece"), ("Coriandre fraîche", 3, "cs"),
         ("Persil", 2, "cs"), ("Cumin moulu", 1, "cc"), ("Paprika", 1, "cc"),
         ("Jus de citron", 3, "cs"), ("Huile d'olive", 4, "cs"), ("Sel", 1, "cc")],
        ["Mixer l'ail, la coriandre, le persil, le cumin, le paprika, le citron, l'huile et le sel.",
         "Enrober les filets de poisson de cette chermoula et laisser mariner 30 minutes au frais.",
         "Disposer le poisson dans un plat et cuire 20 à 25 minutes au four à 180 °C.",
         "Servir chaud avec du citron et du pain."],
    ),
    (
        "Tajine tunisien au poulet", "Plat principal", "moyen", 25, 40, 6,
        "Gratin salé aux œufs, au poulet effiloché, aux pommes de terre et au "
        "fromage, doré au four. Rien à voir avec le tajine marocain.",
        [("Poulet", 300, "g"), ("Œuf", 6, "piece"), ("Fromage râpé", 100, "g"),
         ("Persil", 3, "cs"), ("Pomme de terre", 2, "piece"),
         ("Huile d'olive", 2, "cs"), ("Sel", 1, "cc"), ("Poivre noir", 1, "cc"),
         ("Curcuma", 1, "cc")],
        ["Cuire le poulet à l'eau salée, puis l'effilocher. Cuire et écraser les pommes de terre.",
         "Battre les œufs avec le curcuma, le sel et le poivre.",
         "Ajouter le poulet, les pommes de terre, le persil haché et la moitié du fromage.",
         "Verser dans un plat huilé, couvrir du reste de fromage et cuire 30 minutes à 180 °C jusqu'à dorure."],
    ),
    # ---------------- Desserts ----------------
    (
        "Bambalouni", "Dessert", "moyen", 15, 15, 6,
        "Beignet tunisien moelleux, frit puis roulé dans le sucre.",
        [("Farine", 500, "g"), ("Levure boulangère", 7, "g"), ("Sucre", 100, "g"),
         ("Œuf", 1, "piece"), ("Eau", 300, "ml"), ("Huile de friture", 500, "ml"),
         ("Sel", 1, "cc")],
        ["Mélanger la farine, la levure, le sel, l'œuf et l'eau tiède pour obtenir une pâte collante.",
         "Pétrir 10 minutes, puis laisser lever 1 heure à couvert.",
         "Prélever des boules de pâte et les faire frire dans l'huile chaude jusqu'à ce qu'elles soient dorées.",
         "Les égoutter, puis les rouler aussitôt dans le sucre."],
    ),
    (
        "Samsa aux amandes", "Dessert", "difficile", 45, 20, 8,
        "Triangles de feuilles de brick fourrés à la pâte d'amandes parfumée "
        "à la fleur d'oranger, dorés puis plongés dans le miel.",
        [("Feuille de brick", 8, "piece"), ("Amandes", 250, "g"), ("Sucre", 100, "g"),
         ("Cannelle", 1, "cc"), ("Eau de fleur d'oranger", 2, "cs"),
         ("Beurre", 50, "g"), ("Miel", 200, "g"), ("Huile de friture", 300, "ml"),
         ("Eau", 100, "ml")],
        ["Mixer les amandes avec le sucre, la cannelle, le beurre fondu et l'eau de fleur d'oranger.",
         "Couper chaque feuille de brick en deux, déposer une cuillerée de farce et plier en triangle.",
         "Frire les samsas jusqu'à ce qu'ils soient dorés, puis les égoutter.",
         "Chauffer le miel avec l'eau, y plonger les samsas chauds, puis les égoutter sur une grille."],
    ),
    (
        "Salade de fruits à la fleur d'oranger", "Dessert", "facile", 15, 0, 4,
        "Oranges, pommes, bananes et dattes parfumées à l'eau de fleur d'oranger.",
        [("Orange", 3, "piece"), ("Pomme", 2, "piece"), ("Banane", 2, "piece"),
         ("Datte", 6, "piece"), ("Eau de fleur d'oranger", 1, "cs"),
         ("Sucre", 2, "cs"), ("Jus de citron", 1, "cs")],
        ["Éplucher et couper les oranges, les pommes et les bananes en morceaux.",
         "Dénoyauter les dattes et les couper en lamelles.",
         "Mélanger les fruits avec le sucre, le citron et l'eau de fleur d'oranger.",
         "Laisser reposer 30 minutes au frais avant de servir."],
    ),
    # ---------------- Boissons ----------------
    (
        "Thé à la menthe aux pignons", "Boisson", "facile", 5, 10, 4,
        "Thé vert sucré et parfumé à la menthe, servi avec des pignons de pin.",
        [("Thé vert", 2, "cs"), ("Menthe fraîche", 20, "g"), ("Sucre", 4, "cs"),
         ("Eau", 1, "l"), ("Pignons de pin", 30, "g")],
        ["Faire bouillir l'eau, puis infuser le thé 3 minutes avec le sucre.",
         "Ajouter la menthe et laisser infuser 2 minutes.",
         "Verser dans des verres et déposer quelques pignons dans chacun."],
    ),
    (
        "Citronnade à la fleur d'oranger", "Boisson", "facile", 10, 0, 4,
        "Boisson fraîche de citron pressé, parfumée à la fleur d'oranger et à la menthe.",
        [("Citron", 4, "piece"), ("Sucre", 6, "cs"), ("Eau", 1, "l"),
         ("Eau de fleur d'oranger", 1, "cs"), ("Menthe fraîche", 10, "g")],
        ["Presser les citrons et dissoudre le sucre dans le jus.",
         "Ajouter l'eau et l'eau de fleur d'oranger, puis mélanger.",
         "Servir très frais avec des feuilles de menthe et des glaçons."],
    ),
]


def obtenir_categorie(nom):
    return (Categorie.objects.filter(nom__iexact=nom).first()
            or Categorie.objects.create(nom=nom))


def obtenir_ingredient(nom):
    # Même normalisation que Ingredient.save() (strip + capitalize)
    nom = nom.strip().capitalize()
    return (Ingredient.objects.filter(nom__iexact=nom).first()
            or Ingredient.objects.create(nom=nom))


class Command(BaseCommand):
    help = "Charge des recettes tunisiennes de démonstration (relançable sans doublon)."

    def handle(self, *args, **options):
        creees, ignorees = 0, 0

        for (titre, categorie, difficulte, prep, cuisson, personnes,
             description, lignes, etapes) in RECETTES:

            if Recette.objects.filter(titre__iexact=titre).exists():
                self.stdout.write(f"  - ignorée (existe déjà) : {titre}")
                ignorees += 1
                continue

            with transaction.atomic():
                recette = Recette.objects.create(
                    titre=titre,
                    description=description,
                    temps_preparation=prep,
                    temps_cuisson=cuisson,
                    nb_personnes=personnes,
                    difficulte=difficulte,
                    categorie=obtenir_categorie(categorie),
                    publiee=True,
                )
                for nom, quantite, unite in lignes:
                    RecetteIngredient.objects.create(
                        recette=recette,
                        ingredient=obtenir_ingredient(nom),
                        quantite=Decimal(str(quantite)),
                        unite=unite,
                    )
                for numero, texte in enumerate(etapes, start=1):
                    Etape.objects.create(recette=recette, numero=numero, description=texte)

            self.stdout.write(self.style.SUCCESS(f"  + créée : {titre}"))
            creees += 1

        self.stdout.write(self.style.SUCCESS(
            f"Terminé : {creees} recette(s) créée(s), {ignorees} ignorée(s)."))
