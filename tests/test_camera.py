"""Tests unitaires de la classe Camera.

Auteur : Salim Hadji Houssam
"""

import unittest
from types import SimpleNamespace  # objet fabriqué à la volée avec les attributs qu'on lui donne

from model.camera import Camera


class TestCamera(unittest.TestCase):
    def setUp(self):
        self.camera = Camera()
        # fausse voiture : la caméra ne lit que ces trois attributs, donc on évite la vraie classe Voiture
        self.voiture = SimpleNamespace(immatriculation="AB-123-CD", hauteur=1.5, longueur=2.4)

    # cas normal : la caméra renvoie la hauteur de la voiture (assertAlmostEqual : égalité à la précision des flottants près)
    def test_capturer_hauteur(self):
        hauteur_recu = self.camera.capturerHauteur(self.voiture)
        self.assertAlmostEqual(hauteur_recu, 1.5)

    # cas normal : idem pour la longueur
    def test_capturer_longueur(self):
        longueur_recu = self.camera.capturerLongueur(self.voiture)
        self.assertAlmostEqual(longueur_recu, 2.4)

    # cas normal : idem pour l'immatriculation (une chaîne, donc assertEqual)
    def test_capturer_immatr(self):
        immatricule_recu = self.camera.capturerImmatr(self.voiture)
        self.assertEqual(immatricule_recu, "AB-123-CD")


if __name__ == "__main__":
    unittest.main()

