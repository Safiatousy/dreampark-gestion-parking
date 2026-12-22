"""Tests de la couleur des messages (rouge, orange, vert) décidée par le contrôleur.

Auteur : Safiatou Sy
"""
import unittest

from controller.parking_controller import ParkingController


class TestControllerMessages(unittest.TestCase):
    """Niveau d'un message : erreur, attention ou succès."""

    def setUp(self):
        """Un contrôleur sans accès : le niveau ne dépend que du texte."""
        self.controleur = ParkingController(None)

    def niveau(self, texte):
        """Raccourci : niveau d'un texte."""
        return self.controleur.niveau_message(texte)

    def test_les_refus_sont_des_erreurs(self):
        """Un refus ou une impossibilité s'affiche en rouge."""
        for texte in ("Client refusé : le nom est obligatoire",
                      "Voiture refusée : l'immatriculation AB existe déjà",
                      "Service refusé : la voiture n'est pas dans le parking",
                      "Abonnement refusé : offre inconnue (X)",
                      "Aucune place disponible pour votre véhicule",
                      "Aucune voiture à récupérer",
                      "Ticket invalide",
                      "Seuil invalide : entre un nombre entier supérieur ou égal à 1",
                      "Chargement impossible : fichier illisible",
                      "Édition Excel impossible : openpyxl n'est pas installé"):
            self.assertEqual(self.niveau(texte), "erreur", texte)

    def test_les_precautions_sont_orange(self):
        """Une information ou une précaution s'affiche en orange."""
        for texte in ("Sélectionne d'abord un client dans la liste",
                      "Choisis d'abord un client",
                      "Aucune donnée disponible",
                      "Sauvegarde indisponible : aucune base de données n'est branchée",
                      "Awa a déjà l'offre Abonné",
                      "Awa n'a pas d'abonnement",
                      "Awa est déjà enregistré (n°1) : la voiture BB-222-BB est ajoutée à son compte"):
            self.assertEqual(self.controleur.niveau_message(texte), "attention", texte)

    def test_les_reussites_sont_vertes(self):
        """Une action réussie s'affiche en vert."""
        for texte in ("Ticket délivré à Awa - place A1",
                      "Client Awa (n°1) ajouté : Classique",
                      "Données enregistrées",
                      "Données chargées : 3 client(s)",
                      "Awa est maintenant : Super-abonné",
                      "Voiture AA-111-AA rendue à son propriétaire"):
            self.assertEqual(self.niveau(texte), "succes", texte)

    def test_une_erreur_l_emporte_sur_le_reste(self):
        """Dans un message de plusieurs lignes, la ligne la plus grave décide."""
        self.assertEqual(self.niveau("Ticket délivré\nAbonnement refusé : offre inconnue (X)"), "erreur")
        self.assertEqual(self.niveau("Ticket délivré\nAwa a déjà l'offre Abonné"), "attention")


if __name__ == "__main__":
    unittest.main()