"""Tests de l'abonnement des clients et des choix faits à la borne (paiement, abonnement) via le contrôleur.

Auteur : Safiatou Sy
"""
import unittest

from controller.parking_controller import ParkingController
from model.abonnement import Abonnement
from model.client import Client
from model.parking import Parking


class FauxAcces:
    """Un accès réduit à l'entrée : il fait entrer la première voiture qui est dehors."""

    def __init__(self, parking):
        """Garde le parking."""
        self.monParking = parking

    def lancerProcedureEntree(self, client):
        """Gare la première voiture dehors, s'il y en a une."""
        for voiture in client.mesVoitures:
            if not voiture.estDansParking:
                voiture.estDansParking = True
                return "Ticket délivré"
        return "Aucune voiture à faire entrer"


class TestControllerAbonnement(unittest.TestCase):
    """Abonnement, désabonnement et choix faits à la borne."""
    def setUp(self):
        """Un parking avec trois offres et un client classique avec une voiture."""
        Parking.reset()
        self.parking = Parking()
        self.parking.addAbonnement(Abonnement("Passager Jour", 20.0))
        self.parking.addAbonnement(Abonnement("Passager Nuit", 20.0))
        self.parking.addAbonnement(Abonnement("Pack Garantie", 60.0, estPackGar=True))
        self.controleur = ParkingController(FauxAcces(self.parking))
        self.client = Client(1, "Awa Diallo", "1 rue A")
        self.voiture = self.client.nouvelleVoiture("AB-123-CD", 1.5, 4.2)

    def tearDown(self):
        """Oublie le parking."""
        Parking.reset()

    # s'abonner, changer d'offre, se désabonner
    def test_abonner_un_client_classique(self):
        """Un client classique devient abonné."""
        message = self.controleur.abonner_client(self.client, "Passager Jour")
        self.assertTrue(self.client.estAbonne)
        self.assertFalse(self.client.estSuperAbonne)
        self.assertIn("Abonné", message)

    def test_pack_garantie_donne_le_statut_super_abonne(self):
        """Le Pack Garantie fait un super-abonné."""
        message = self.controleur.abonner_client(self.client, "Pack Garantie")
        self.assertTrue(self.client.estSuperAbonne)
        self.assertIn("Super-abonné", message)

    def test_changer_d_offre_rompt_l_ancien_contrat(self):
        """Changer d'offre termine l'ancien contrat et en ouvre un."""
        self.controleur.abonner_client(self.client, "Passager Jour")
        ancien = self.client.monContrat
        self.controleur.abonner_client(self.client, "Passager Nuit")
        self.assertFalse(ancien.estEnCours)
        self.assertTrue(self.client.monContrat.estEnCours)
        self.assertEqual(self.client.monAbonnement.libelle, "Passager Nuit")

    def test_meme_offre_deux_fois(self):
        """Reprendre la même offre ne change rien."""
        self.controleur.abonner_client(self.client, "Passager Jour")
        contrat = self.client.monContrat
        message = self.controleur.abonner_client(self.client, "Passager Jour")
        self.assertIn("a déjà l'offre", message)
        self.assertIs(self.client.monContrat, contrat)          # rien n'a changé

    def test_offre_inconnue(self):
        """Une offre inconnue est refusée."""
        message = self.controleur.abonner_client(self.client, "Offre fantôme")
        self.assertTrue(message.startswith("Abonnement refusé"))
        self.assertFalse(self.client.estAbonne)

    def test_desabonner(self):
        """Se désabonner rompt le contrat."""
        self.controleur.abonner_client(self.client, "Passager Jour")
        contrat = self.client.monContrat
        message = self.controleur.desabonner_client(self.client)
        self.assertFalse(self.client.estAbonne)
        self.assertFalse(contrat.estEnCours)
        self.assertIn("n'est plus abonné", message)

    def test_desabonner_un_super_abonne_le_desinscrit_du_pack(self):
        """Le désabonnement retire le statut de super-abonné."""
        self.controleur.abonner_client(self.client, "Pack Garantie")
        self.controleur.desabonner_client(self.client)
        self.assertFalse(self.client.estSuperAbonne)

    def test_desabonner_un_client_sans_abonnement(self):
        """Un message le dit si le client n'a pas d'abonnement."""
        self.assertIn("n'a pas d'abonnement", self.controleur.desabonner_client(self.client))

    # les choix à la borne
    def test_entree_avec_paiement_et_abonnement(self):
        """Le paiement est affiché et l'abonnement choisi est pris."""
        message = self.controleur.se_garer_avec_choix(self.client, "Espèces", "Passager Jour")
        self.assertIn("Ticket délivré", message)
        self.assertIn("Mode de paiement choisi : Espèces", message)
        self.assertTrue(self.client.estAbonne)

    def test_entree_avec_paiement_sans_abonnement(self):
        """Sans offre choisie, le client reste classique."""
        message = self.controleur.se_garer_avec_choix(self.client, "Carte bancaire", None)
        self.assertIn("Mode de paiement choisi : Carte bancaire", message)
        self.assertFalse(self.client.estAbonne)

    def test_entree_refusee_n_enregistre_aucun_choix(self):
        """Si la voiture n'entre pas, aucun abonnement n'est pris."""
        self.voiture.estDansParking = True                       # plus de voiture à faire entrer
        message = self.controleur.se_garer_avec_choix(self.client, "Espèces", "Passager Jour")
        self.assertEqual(message, "Aucune voiture à faire entrer")
        self.assertFalse(self.client.estAbonne)

    def test_client_deja_abonne_n_a_pas_de_choix(self):
        """Les choix de la borne sont ignorés pour un abonné."""
        self.controleur.abonner_client(self.client, "Passager Jour")
        message = self.controleur.se_garer_avec_choix(self.client, "Espèces", "Passager Nuit")
        self.assertEqual(message, "Ticket délivré")
        self.assertEqual(self.client.monAbonnement.libelle, "Passager Jour")

    def test_mode_de_paiement_inconnu_est_ignore(self):
        """Un mode de paiement inconnu n'est pas affiché."""
        message = self.controleur.se_garer_avec_choix(self.client, "Bitcoin", None)
        self.assertNotIn("Bitcoin", message)


if __name__ == "__main__":
    unittest.main()