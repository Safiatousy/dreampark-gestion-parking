"""Tests unitaires de la classe Place.

Auteurs : Safiatou Sy
"""

import unittest  # module de tests

from model.place import Place  # la classe à tester
from model.placement import Placement  # vrais objets Placement et Voiture : ce sont des classes simples,
from model.voiture import Voiture      # pas besoin de faux objets ici

class TestPlace(unittest.TestCase):

    def setUp(self):  # avant chaque test, on crée une place neuve
        self.place = Place(1, "A", 5.0, 2.0)  # numéro 1, niveau A, 5 m de long, 2 m de haut

    # cas normal : une place neuve garde ses valeurs et est libre
    def test_creation_place(self):
        self.assertEqual(self.place.numero, 1)
        self.assertEqual(self.place.niveau, "A")
        self.assertEqual(self.place.longueur, 5.0)
        self.assertEqual(self.place.hauteur, 2.0)
        self.assertTrue(self.place.estLibre)

    # cas normal : idPlace est calculé (niveau + numéro), y compris pour un numéro à deux chiffres
    def test_identifiant_calcule(self):
        self.assertEqual(self.place.idPlace, "A1")
        self.assertEqual(Place(15, "C", 5.0, 2.0).idPlace, "C15")

    # cas particulier de la Partie 0 : même numéro dans deux niveaux, les identifiants restent différents
    def test_meme_numero_niveaux_differents(self):
        autre = Place(1, "B", 5.0, 2.0)
        self.assertNotEqual(self.place.idPlace, autre.idPlace)

    # cas normal : une place libre accepte le placement et devient occupée
    def test_add_placement_p_sur_place_libre(self):
        voiture = Voiture("AB-123-CD", 1.5, 4.2)
        p = Placement(voiture, self.place)
        resultat = self.place.addPlacementP(p)
        self.assertTrue(resultat)
        self.assertIn(p, self.place.mesPlacements)
        self.assertFalse(self.place.estLibre)

    # cas particulier de la Partie 0 : une place occupée refuse un second placement et ne change pas
    def test_add_placement_p_sur_place_occupee(self):
        premier = Placement(Voiture("AB-123-CD", 1.5, 4.2), self.place)
        second = Placement(Voiture("EF-456-GH", 1.4, 4.0), self.place)
        self.place.addPlacementP(premier)
        resultat = self.place.addPlacementP(second)
        self.assertFalse(resultat)
        self.assertNotIn(second, self.place.mesPlacements)
        self.assertEqual(self.place.mesPlacements, [premier])
        self.assertFalse(self.place.estLibre)

if __name__ == "__main__":
    unittest.main()
