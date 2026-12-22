"""Tests unitaires de la classe PanneauAffichage.

Auteur : Salim Hadji Houssam
"""

import unittest
from types import SimpleNamespace  # objet fabriqué à la volée avec les attributs qu'on lui donne

from model.panneau_affichage import PanneauAffichage


class TestPanneauAffichage(unittest.TestCase):
    # un panneau neuf pour chaque test
    def setUp(self):
        self.panneau = PanneauAffichage()

    # cas normal : le panneau affiche le nombre de places libres
    def test_affiche_nombre_places(self):
        # faux parking : le panneau ne lit que nbPlacesLibres, et on fixe sa valeur sans fabriquer 42 places
        faux_parking = SimpleNamespace(nbPlacesLibres=42)
        texte = self.panneau.afficherNbPlacesDisponibles(faux_parking)
        self.assertEqual(texte, "42 places disponibles")

    # cas limite : à 0 place libre, le panneau affiche « Parking complet »
    def test_affiche_parking_complet(self):
        faux_parking = SimpleNamespace(nbPlacesLibres=0)
        texte = self.panneau.afficherNbPlacesDisponibles(faux_parking)
        self.assertEqual(texte, "Parking complet")

    # cas limite : une seule place libre, le texte est au singulier
    def test_affiche_une_place_au_singulier(self):
        faux_parking = SimpleNamespace(nbPlacesLibres=1)
        texte = self.panneau.afficherNbPlacesDisponibles(faux_parking)
        self.assertEqual(texte, "1 place disponible")

    # règle : le panneau n'affiche rien au départ, puis garde le dernier texte affiché
    def test_le_panneau_garde_le_texte_affiche(self):
        self.assertIsNone(self.panneau.texte)
        self.panneau.afficherNbPlacesDisponibles(SimpleNamespace(nbPlacesLibres=42))
        self.assertEqual(self.panneau.texte, "42 places disponibles")


if __name__ == "__main__":

    unittest.main()
