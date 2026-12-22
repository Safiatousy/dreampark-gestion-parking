"""Tests unitaires de la classe Teleporteur.

Auteur : Salim Hadji Houssam
"""

import unittest

# Ici pas de faux objets : le téléporteur relie une vraie voiture et une vraie place,
# et on veut vérifier que les deux sont bien modifiées.
from model.teleporteur import Teleporteur
from model.voiture import Voiture
from model.place import Place


class TestTeleporteur(unittest.TestCase):
    def setUp(self):
        self.teleporteur = Teleporteur()
        self.voiture = Voiture("AB-123-CD", 1.5, 4.2)
        self.place = Place(1, "A", 5.0, 2.0)

    # cas normal : téléporter crée un placement et la voiture le garde dans son historique
    def test_teleporter_voiture_cree_un_placement(self):
        placement = self.teleporteur.teleporterVoiture(self.voiture, self.place)
        self.assertIsNotNone(placement)
        self.assertIn(placement, self.voiture.mesPlacements)

    # cas normal : la place devient occupée
    def test_teleporter_voiture_occupe_la_place(self):
        self.teleporteur.teleporterVoiture(self.voiture, self.place)
        self.assertFalse(self.place.estLibre)

    # cas d'erreur : place déjà occupée, aucun placement n'est créé et rien ne change
    def test_teleporter_voiture_sur_place_occupee(self):
        premier = self.teleporteur.teleporterVoiture(self.voiture, self.place)
        autre = Voiture("EF-456-GH", 1.4, 4.0)
        self.assertIsNone(self.teleporteur.teleporterVoiture(autre, self.place))
        self.assertEqual(autre.mesPlacements, [])                  # la seconde voiture n'a rien reçu
        self.assertFalse(autre.estDansParking)
        self.assertEqual(self.place.mesPlacements, [premier])      # la place garde le premier placement

    # cas particulier : le super-abonné a une place réservée, on vérifie seulement le message
    def test_teleporter_super_abonne(self):
        texte = self.teleporteur.teleporterVoitureSuperAbonne(self.voiture)
        self.assertIn("AB-123-CD", texte)
        self.assertIn("place réservée", texte)


    # cas normal : la sortie libère la place et met la voiture dehors
    def test_sortie_libere_la_place_et_la_voiture(self):
        self.teleporteur.teleporterVoiture(self.voiture, self.place)       # la voiture entre
        message = self.teleporteur.teleporterVoitureSortie(self.voiture)   # puis elle sort
        self.assertTrue(self.place.estLibre)
        self.assertFalse(self.voiture.estDansParking)
        self.assertIsNone(self.voiture.placementEnCours())
        self.assertIn(self.voiture.immatriculation, message)

    # règle : le placement reste dans l'historique, avec une date de fin
    def test_sortie_garde_l_historique_avec_une_date_de_fin(self):
        placement = self.teleporteur.teleporterVoiture(self.voiture, self.place)
        self.teleporteur.teleporterVoitureSortie(self.voiture)
        self.assertIn(placement, self.voiture.mesPlacements)   # l'historique reste
        self.assertFalse(placement.estEnCours)
        self.assertIsNotNone(placement.dateFin)                # le départ est daté

    # cas particulier : une voiture sans placement (super-abonné) sort aussi
    def test_sortie_d_une_voiture_sans_placement(self):
        self.voiture.estDansParking = True                     # cas du super-abonné : pas de placement
        message = self.teleporteur.teleporterVoitureSortie(self.voiture)
        self.assertFalse(self.voiture.estDansParking)
        self.assertIn(self.voiture.immatriculation, message)



if __name__ == "__main__":
    unittest.main()
