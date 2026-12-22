"""Tests du texte du panneau d'affichage donné par le contrôleur.

Auteur : Safiatou Sy
"""
import unittest

from controller.parking_controller import ParkingController
from model.panneau_affichage import PanneauAffichage


class FauxParking:
    """Un parking réduit à ce que le contrôleur lit."""

    def __init__(self, libres):
        """Garde le nombre de places libres."""
        self.nbPlacesLibres = libres


class FauxAcces:
    """Un accès réduit à son parking et à son panneau."""
    def __init__(self, libres):
        """Crée le faux parking."""
        self.monParking = FauxParking(libres)

    def actionnerPanneau(self):
        """Comme Acces : le texte vient d'un vrai PanneauAffichage."""
        return PanneauAffichage().afficherNbPlacesDisponibles(self.monParking)


class TestControllerPanneau(unittest.TestCase):
    """Texte du panneau donné par le contrôleur."""
    def texte(self, libres):
        """Texte obtenu pour un nombre de places libres."""
        return ParkingController(FauxAcces(libres)).texte_panneau()

    def test_plusieurs_places(self):
        """Pluriel quand il reste plusieurs places."""
        self.assertEqual(self.texte(27), "27 places disponibles")

    def test_une_seule_place(self):
        """Singulier pour une place."""
        self.assertEqual(self.texte(1), "1 place disponible")

    def test_parking_complet(self):
        """Message particulier quand il n'y a plus de place."""
        self.assertEqual(self.texte(0), "Parking complet")

    def test_le_texte_suit_le_parking(self):
        """Le texte est recalculé à chaque appel."""
        acces = FauxAcces(5)
        controleur = ParkingController(acces)
        acces.monParking.nbPlacesLibres = 4          # une voiture est entrée
        self.assertEqual(controleur.texte_panneau(), "4 places disponibles")

    def test_le_texte_vient_de_l_acces(self):
        """Le contrôleur n'a pas sa propre règle : il rend le texte donné par l'accès."""
        acces = FauxAcces(5)
        acces.actionnerPanneau = lambda: "texte de l'accès"
        self.assertEqual(ParkingController(acces).texte_panneau(), "texte de l'accès")


if __name__ == "__main__":
    unittest.main()