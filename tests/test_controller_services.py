"""Tests de la demande de services par le contrôleur : lecture des textes saisis dans l'écran Services.

Auteur : Safiatou Sy
"""
import unittest

from controller.parking_controller import ParkingController
from model.abonnement import Abonnement
from model.client import Client


class FauxAcces:
    """Un accès qui note ses appels, sans rien faire sortir ni entrer."""

    def __init__(self):
        """Aucun appel pour l'instant."""
        self.appels = []

    def lancerProcedureSortie(self, client, immatriculation=None):
        """Note la sortie demandée."""
        self.appels.append(("sortie", immatriculation))

    def regarerVoiture(self, voiture, avait_une_place):
        """Note le retour demandé."""
        self.appels.append(("regarer", voiture.immatriculation))


class TestControllerServices(unittest.TestCase):
    """Demandes de service à partir des textes saisis."""
    def setUp(self):
        """Un client abonné dont la voiture est garée."""
        self.acces = FauxAcces()
        self.controleur = ParkingController(self.acces)
        self.client = Client(1, "Awa Diallo", "1 rue A")
        self.client.sAbonner(Abonnement("Passager Jour", 20.0))
        self.voiture = self.client.nouvelleVoiture("AB-123-CD", 1.5, 4.2)
        self.voiture.estDansParking = True

    def demander(self, service, client=None, imma="AB-123-CD", date="15/12/2099", heure="9",
                 adresse="12 rue des Lilas", voiturier="2"):
        """Demande un service avec une saisie correcte par défaut."""
        return self.controleur.demander_service(client or self.client, service, imma, date, heure,
                                                adresse, voiturier)

    def test_voitures_garees(self):
        """Seules les voitures garées sont proposées."""
        autre = self.client.nouvelleVoiture("EF-456-GH", 1.4, 4.0)      # reste dehors
        self.assertEqual(self.controleur.voitures_garees(self.client), ["AB-123-CD"])
        autre.estDansParking = True
        self.assertEqual(self.controleur.voitures_garees(self.client), ["AB-123-CD", "EF-456-GH"])

    def test_maintenance(self):
        """La voiture sort, puis revient."""
        self.assertEqual(self.demander("maintenance"), "Maintenance effectuée sur la voiture AB-123-CD")
        self.assertEqual(self.acces.appels, [("sortie", "AB-123-CD"), ("regarer", "AB-123-CD")])

    def test_entretien(self):
        """L'entretien rend son rapport."""
        self.assertEqual(self.demander("entretien"), "Entretien effectué")

    def test_livraison(self):
        """La livraison confirme le voiturier et l'adresse."""
        message = self.demander("livraison")
        self.assertIn("Le voiturier n°2 livre la voiture AB-123-CD le 15/12/2099 à 9h", message)
        self.assertIn("Livraison effectuée le 2099-12-15 à 9 h à l'adresse 12 rue des Lilas", message)

    def test_service_inconnu(self):
        """Un service inconnu est signalé."""
        self.assertEqual(self.demander("lavage"), "Service inconnu : lavage")

    def test_date_mal_ecrite(self):
        """La date doit être au format jj/mm/aaaa."""
        self.assertIn("jj/mm/aaaa", self.demander("livraison", date="2099-12-15"))
        self.assertEqual(self.acces.appels, [])                         # la voiture n'est pas sortie

    def test_date_deja_passee(self):
        """Une date passée est refusée."""
        self.assertTrue(self.demander("livraison", date="01/01/2000").startswith("Service refusé"))
        self.assertEqual(self.acces.appels, [])

    def test_heure_pas_un_nombre(self):
        """L'heure doit être un nombre."""
        self.assertIn("nombres entiers", self.demander("livraison", heure="neuf"))

    def test_heure_impossible(self):
        """L'heure 25 est refusée."""
        self.assertTrue(self.demander("livraison", heure="25").startswith("Service refusé"))

    def test_voiturier_manquant(self):
        """Le numéro du voiturier est obligatoire."""
        self.assertIn("nombres entiers", self.demander("livraison", voiturier=""))

    def test_adresse_vide(self):
        """L'adresse de livraison est obligatoire."""
        self.assertTrue(self.demander("livraison", adresse="  ").startswith("Service refusé"))

    def test_client_classique_refuse(self):
        """Les services sont réservés aux abonnés."""
        classique = Client(2, "Karim", "2 rue B")
        voiture = classique.nouvelleVoiture("XX-111-XX", 1.5, 4.0)
        voiture.estDansParking = True
        message = self.demander("maintenance", client=classique, imma="XX-111-XX")
        self.assertEqual(message, Client.MESSAGE_SERVICE_REFUSE)

    def test_voiture_pas_dans_le_parking(self):
        """La voiture doit être garée."""
        self.voiture.estDansParking = False
        self.assertEqual(self.demander("entretien"), "Service refusé : la voiture n'est pas dans le parking")

    def test_voiture_d_un_autre_client(self):
        """La voiture doit appartenir au client."""
        self.assertEqual(self.demander("entretien", imma="ZZ-000-ZZ"),
                         "Service refusé : cette voiture n'appartient pas au client")


if __name__ == "__main__":
    unittest.main()