"""Tests des méthodes du contrôleur qui servent l'écran Statistiques (lecture du seuil saisi).

Auteur : Safiatou Sy
"""
import os
import tempfile
import unittest

from controller.parking_controller import ParkingController


class FauxStatistiques:
    """Des statistiques toutes prêtes, qui notent le seuil reçu."""

    def __init__(self, vide=False):
        """vide : aucune donnée à rendre."""
        self.vide = vide
        self.seuilRecu = None

    def passagesParVoiture(self):
        """Passages par voiture tout prêts."""
        return {} if self.vide else {"AB-123-CD": 2}

    def passagesParClient(self):
        """Passages par client tout prêts."""
        return {} if self.vide else {"Awa Diallo (n°1)": 2}

    def passagesParNiveau(self):
        """Passages par niveau tout prêts."""
        return {} if self.vide else {"A": 2}

    def activiteParService(self):
        """Activité par service toute prête."""
        return {} if self.vide else {"Maintenance": 1}

    def clientsReguliers(self, seuil):
        """Note le seuil reçu et ne renvoie personne."""
        self.seuilRecu = seuil
        return {}


class TestControllerEcranStatistiques(unittest.TestCase):
    """Lecture du seuil, affichage et export."""
    def setUp(self):
        """Un contrôleur avec de fausses statistiques."""
        self.stats = FauxStatistiques()
        self.controleur = ParkingController(acces=None, statistiques=self.stats)

    # le seuil
    def test_seuil_valide(self):
        """Les espaces autour du nombre sont acceptés."""
        self.assertEqual(self.controleur.lire_seuil("3"), 3)
        self.assertEqual(self.controleur.lire_seuil("  5 "), 5)

    def test_seuil_invalide(self):
        """Le seuil doit être un entier d'au moins 1."""
        for texte in ("", "abc", "0", "-2", "2.5"):
            self.assertIsNone(self.controleur.lire_seuil(texte), texte)

    # l'affichage
    def test_afficher_donne_le_meme_texte_que_consulter(self):
        """L'affichage reprend la consultation."""
        self.assertEqual(self.controleur.afficher_statistiques("3"), self.controleur.consulter_statistiques(3))

    def test_afficher_transmet_le_seuil_lu(self):
        """Le seuil saisi arrive aux statistiques."""
        self.controleur.afficher_statistiques(" 4 ")
        self.assertEqual(self.stats.seuilRecu, 4)

    def test_afficher_avec_un_seuil_invalide(self):
        """Rien n'est calculé avec un seuil invalide."""
        self.assertEqual(self.controleur.afficher_statistiques("abc"), ParkingController.MESSAGE_SEUIL_INVALIDE)
        self.assertIsNone(self.stats.seuilRecu)                 # les statistiques n'ont pas été calculées

    def test_afficher_sans_aucune_donnee(self):
        """Un message le dit quand il n'y a rien."""
        controleur = ParkingController(acces=None, statistiques=FauxStatistiques(vide=True))
        self.assertEqual(controleur.afficher_statistiques("3"), ParkingController.MESSAGE_AUCUNE_DONNEE)

    # l'export
    def test_exporter_ecrit_le_fichier(self):
        """L'export crée le fichier demandé."""
        with tempfile.TemporaryDirectory() as dossier:
            chemin = os.path.join(dossier, "stats.txt")
            message = self.controleur.exporter_statistiques("texte", chemin, "3")
            self.assertEqual(message, f"Statistiques écrites dans {chemin}")
            self.assertTrue(os.path.exists(chemin))

    def test_exporter_avec_un_seuil_invalide(self):
        """Aucun fichier avec un seuil invalide."""
        with tempfile.TemporaryDirectory() as dossier:
            chemin = os.path.join(dossier, "stats.txt")
            message = self.controleur.exporter_statistiques("texte", chemin, "0")
            self.assertEqual(message, ParkingController.MESSAGE_SEUIL_INVALIDE)
            self.assertFalse(os.path.exists(chemin))            # rien n'a été écrit

    def test_exporter_dans_un_format_inconnu(self):
        """Un format inconnu est refusé."""
        message = self.controleur.exporter_statistiques("pdf", "stats.pdf", "3")
        self.assertEqual(message, "Format inconnu : pdf")


if __name__ == "__main__":
    unittest.main()