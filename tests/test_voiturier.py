"""Tests unitaires de la classe Voiturier.

Auteur : Safiatou Sy
"""

import unittest
from datetime import date               # pour fabriquer une date dans les tests

from model.voiturier import Voiturier
from model.voiture import Voiture


class TestVoiturier(unittest.TestCase):

    def setUp(self):                    # avant chaque test : un voiturier, une voiture, un jour
        self.voiturier = Voiturier(7)
        self.voiture = Voiture("AB-123-CD", 1.5, 4.2)
        self.jour = date(2026, 12, 5)   # le 5 décembre 2026

    # cas normal : le voiturier garde son numéro
    def test_creation_garde_le_numero(self):
        self.assertEqual(self.voiturier.numVoiturier, 7)

    # cas normal : la confirmation reprend la voiture, la date, l'heure et le voiturier
    def test_livrer_voiture_confirme_la_livraison(self):
        resultat = self.voiturier.livrerVoiture(self.voiture, self.jour, 18)
        self.assertIn("AB-123-CD", resultat)
        self.assertIn("05/12/2026", resultat)
        self.assertIn("18h", resultat)
        self.assertIn("7", resultat)

    # cas limites : minuit et 23h sont des heures valides
    def test_heures_limites_acceptees(self):
        self.assertIn("0h", self.voiturier.livrerVoiture(self.voiture, self.jour, 0))
        self.assertIn("23h", self.voiturier.livrerVoiture(self.voiture, self.jour, 23))

    # cas limites : 24h et -1h n'existent pas
    def test_heure_hors_limites_refusee(self):
        with self.assertRaises(ValueError):
            self.voiturier.livrerVoiture(self.voiture, self.jour, 24)
        with self.assertRaises(ValueError):
            self.voiturier.livrerVoiture(self.voiture, self.jour, -1)

    # cas limite : pas de voiture, pas de livraison
    def test_voiture_none_refusee(self):
        with self.assertRaises(ValueError):
            self.voiturier.livrerVoiture(None, self.jour, 18)

    # cas limite : pas de date, pas de livraison
    def test_date_none_refusee(self):
        with self.assertRaises(ValueError):
            self.voiturier.livrerVoiture(self.voiture, None, 18)

    # règle : le voiturier confirme seulement, il ne change pas l'état de la voiture
    def test_ne_modifie_pas_l_etat_de_la_voiture(self):
        self.voiture.estDansParking = True
        self.voiturier.livrerVoiture(self.voiture, self.jour, 18)
        self.assertTrue(self.voiture.estDansParking)


if __name__ == "__main__":
    unittest.main()