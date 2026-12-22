"""Tests de l'écran Se garer : l'offre choisie à la borne n'est jamais gardée.

Ces tests ont besoin d'un affichage : ils sont ignorés si Tk ne peut pas ouvrir de fenêtre.

Auteur : Salim Hadji Houssam
"""
import tkinter as tk
import unittest

from controller.parking_controller import ParkingController
from model.abonnement import Abonnement
from model.acces import Acces
from model.client import Client
from model.parking import Parking
from view.ecran_garer import EcranGarer

AUCUNE = "Aucun abonnement"


class TestEcranGarer(unittest.TestCase):
    """La liste des offres de la borne revient toujours à « Aucun abonnement »."""

    def setUp(self):
        """Un parking neuf, deux clients classiques et l'écran dans une fenêtre cachée."""
        try:
            self.fenetre = tk.Tk()
        except tk.TclError as erreur:
            self.skipTest(f"pas d'affichage : {erreur}")
        self.fenetre.withdraw()
        Parking.reset()
        parking = Parking()
        parking.addAbonnement(Abonnement("Passager Jour", 20.0))
        self.clients = [Client(1, "Awa", "a"), Client(2, "Bob", "b")]
        for client in self.clients:
            client.nouvelleVoiture(f"AA-{client.idClient}", 1.5, 4.0)
        controleur = ParkingController(Acces(parking))
        self.ecran = EcranGarer(self.fenetre, controleur, self.clients,
                                lambda texte: None, lambda: None)

    def tearDown(self):
        """Ferme la fenêtre et oublie le parking."""
        self.fenetre.destroy()
        Parking.reset()

    def choisir(self, position):
        """Choisit un client dans la liste, comme un clic."""
        self.ecran.choix.set(list(self.ecran.parLibelle)[position])
        self.ecran.liste.event_generate("<<ComboboxSelected>>")

    def test_changer_de_client_remet_aucune_offre(self):
        """L'offre choisie pour un client n'est pas proposée au suivant."""
        self.choisir(0)
        self.ecran.offre.set("Passager Jour")
        self.choisir(1)
        self.assertEqual(self.ecran.offre.get(), AUCUNE)

    def test_entrer_remet_aucune_offre(self):
        """Après une entrée avec abonnement, le client suivant n'est pas abonné sans l'avoir choisi."""
        self.choisir(0)
        self.ecran.offre.set("Passager Jour")
        self.ecran.entrer()
        self.assertTrue(self.clients[0].estAbonne)
        self.assertEqual(self.ecran.offre.get(), AUCUNE)
        self.choisir(1)
        self.ecran.entrer()
        self.assertFalse(self.clients[1].estAbonne)

    def test_rafraichir_remet_aucune_offre(self):
        """Revenir sur l'écran efface l'offre sélectionnée."""
        self.choisir(0)
        self.ecran.offre.set("Passager Jour")
        self.ecran.rafraichir()
        self.assertEqual(self.ecran.offre.get(), AUCUNE)


if __name__ == "__main__":
    unittest.main()
