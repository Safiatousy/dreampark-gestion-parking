"""Tests des méthodes de statistiques du contrôleur.

Auteur : Salim Hadji Houssam
"""
import os
import tempfile
import unittest

try:
    import openpyxl
except ImportError:
    openpyxl = None

from controller.parking_controller import ParkingController


class FausseStatistiques:
    """Fausse classe Statistiques : renvoie des dictionnaires fixes (ou vides)."""

    def __init__(self, vide=False):
        self.vide = vide
        self.seuil = None   # le seuil reçu par clientsReguliers

    def _donnees(self, dictionnaire):
        return {} if self.vide else dictionnaire

    def passagesParVoiture(self):
        return self._donnees({"AB-123-CD": 2})

    def passagesParClient(self):
        return self._donnees({"Nass (n°1)": 2})

    def passagesParNiveau(self):
        return self._donnees({"A": 2})

    def activiteParService(self):
        return self._donnees({"Maintenance": 1})

    def clientsReguliers(self, seuil=3):
        self.seuil = seuil
        return self._donnees({"Nass (n°1)": 3})


class TestControleurStatistiques(unittest.TestCase):

    def setUp(self):
        self.stats = FausseStatistiques()
        self.controleur = ParkingController(acces=None, statistiques=self.stats)
        self.dossier = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.dossier.cleanup()

    def chemin(self, nom):
        return os.path.join(self.dossier.name, nom)

    def test_consulter_renvoie_le_texte(self):
        texte = self.controleur.consulter_statistiques()
        self.assertIn("Passages par niveau\n  A : 2", texte)
        self.assertIn("Clients réguliers\n  Nass (n°1) : 3", texte)

    def test_consulter_transmet_le_seuil(self):
        self.controleur.consulter_statistiques(seuil=5)
        self.assertEqual(self.stats.seuil, 5)

    def test_consulter_sans_donnee(self):
        controleur = ParkingController(acces=None, statistiques=FausseStatistiques(vide=True))
        self.assertEqual(controleur.consulter_statistiques(), "Aucune donnée disponible")

    def test_editer_texte_ecrit_le_fichier(self):
        chemin = self.chemin("stat.txt")
        message = self.controleur.editer_statistiques("texte", chemin)
        self.assertEqual(message, f"Statistiques écrites dans {chemin}")
        with open(chemin, encoding="utf-8") as fichier:
            self.assertIn("Passages par niveau", fichier.read())

    def test_editer_html_ecrit_le_fichier(self):
        chemin = self.chemin("stat.html")
        self.controleur.editer_statistiques("html", chemin)
        with open(chemin, encoding="utf-8") as fichier:
            self.assertIn("<h2>Passages par niveau</h2>", fichier.read())

    @unittest.skipIf(openpyxl is None, "openpyxl n'est pas installé")
    def test_editer_excel_ecrit_le_fichier(self):
        chemin = self.chemin("stat.xlsx")
        self.controleur.editer_statistiques("excel", chemin)
        self.assertTrue(os.path.exists(chemin))

    def test_editer_sans_donnee_n_ecrit_rien(self):
        controleur = ParkingController(acces=None, statistiques=FausseStatistiques(vide=True))
        chemin = self.chemin("stat.txt")
        self.assertEqual(controleur.editer_statistiques("texte", chemin), "Aucune donnée disponible")
        self.assertFalse(os.path.exists(chemin))

    def test_consulter_sans_statistiques(self):
        controleur = ParkingController(acces=None)
        self.assertEqual(controleur.consulter_statistiques(), ParkingController.MESSAGE_SANS_STATISTIQUES)

    def test_editer_sans_statistiques(self):
        controleur = ParkingController(acces=None)
        chemin = self.chemin("stat.txt")
        self.assertEqual(controleur.editer_statistiques("texte", chemin), ParkingController.MESSAGE_SANS_STATISTIQUES)
        self.assertFalse(os.path.exists(chemin))

    def test_format_inconnu(self):
        chemin = self.chemin("stat.pdf")
        self.assertEqual(self.controleur.editer_statistiques("pdf", chemin), "Format inconnu : pdf")
        self.assertFalse(os.path.exists(chemin))