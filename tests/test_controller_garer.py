"""Tests des textes que le contrôleur prépare pour les écrans Se garer et Reprendre la voiture.

Auteur : Safiatou Sy
"""
import unittest

from controller.parking_controller import ParkingController
from model.abonnement import Abonnement
from model.client import Client


class TestControllerGarer(unittest.TestCase):
    """Textes et réponses utilisés par les écrans Se garer et Reprendre."""
    def setUp(self):
        """Un contrôleur et un client sans voiture."""
        self.controleur = ParkingController(acces=None)      # ces méthodes n'utilisent pas l'accès
        self.client = Client(3, "Léa Martin", "3 rue C")

    def test_libelle_du_client(self):
        """Le libellé donne le nom et le numéro."""
        self.assertEqual(self.controleur.libelle_client(self.client), "Léa Martin (n°3)")

    def test_proposer_borne(self):
        """La borne est proposée sans client choisi ou à un client classique, pas à un abonné."""
        self.assertTrue(self.controleur.proposer_borne(None))
        self.assertTrue(self.controleur.proposer_borne(self.client))
        self.client.sAbonner(Abonnement("Passager Jour", 20.0))
        self.assertFalse(self.controleur.proposer_borne(self.client))

    def test_client_sans_voiture(self):
        """Sans voiture, aucune ligne."""
        self.assertEqual(self.controleur.etat_voitures(self.client), [])

    def test_voiture_dehors(self):
        """Une voiture neuve est indiquée dehors."""
        self.client.nouvelleVoiture("AB-123-CD", 1.5, 4.2)
        self.assertEqual(self.controleur.etat_voitures(self.client), [("AB-123-CD", 1.5, 4.2, "Dehors")])

    def test_voiture_dans_le_parking(self):
        """Une voiture garée est signalée."""
        voiture = self.client.nouvelleVoiture("AB-123-CD", 1.5, 4.2)
        voiture.estDansParking = True
        self.assertEqual(self.controleur.etat_voitures(self.client)[0][3], "Dans le parking")

    def test_plusieurs_voitures_dans_l_ordre(self):
        """Les voitures gardent leur ordre."""
        self.client.nouvelleVoiture("AA-111-AA", 1.5, 4.0)
        self.client.nouvelleVoiture("BB-222-BB", 1.6, 4.5)
        plaques = [ligne[0] for ligne in self.controleur.etat_voitures(self.client)]
        self.assertEqual(plaques, ["AA-111-AA", "BB-222-BB"])


if __name__ == "__main__":
    unittest.main()