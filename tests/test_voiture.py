"""Tests unitaires de la classe Voiture.

Auteurs : Safiatou Sy
"""

import unittest  # le module de tests fourni avec Python

from datetime import datetime

from model.voiture import Voiture  # on importe la classe à tester
from model.place import Place          # vraie Place : les tests de Voiture ont besoin d'un placement réel
from model.placement import Placement  # idem pour le Placement
from model.parking import Parking      # pour compter les places libres

class TestVoiture(unittest.TestCase):  # une classe de test hérite de TestCase

    def setUp(self):  # exécuté avant CHAQUE test : chaque test repart d'une voiture neuve
        self.voiture = Voiture("AB-123-CD", 1.5, 4.2)  # voiture d'exemple (données de la Partie 0)
        self.place = Place(1, "A", 5.0, 2.0)


    # cas normal : une voiture neuve est bien initialisée (dehors, sans historique)
    def test_creation_voiture(self):  # le nom doit commencer par "test"
        self.assertEqual(self.voiture.immatriculation, "AB-123-CD")
        self.assertEqual(self.voiture.hauteur, 1.5)
        self.assertEqual(self.voiture.longueur, 4.2)
        self.assertFalse(self.voiture.estDansParking)
        self.assertEqual(self.voiture.mesPlacements, [])

    # cas normal : une voiture neuve n'a aucun passage de super-abonné
    def test_passages_super_abonne_vides_au_depart(self):
        self.assertEqual(self.voiture.mesPassagesSuperAbonne, [])

    # cas normal : addPassageSuperAbonne range la date donnée, sans toucher aux placements
    def test_add_passage_super_abonne_date_donnee(self):
        entree = datetime(2026, 12, 7, 9, 30)
        self.voiture.addPassageSuperAbonne(entree)
        self.assertEqual(self.voiture.mesPassagesSuperAbonne, [entree])
        self.assertEqual(self.voiture.mesPlacements, [])

    # cas limite : sans date donnée, on prend l'instant présent (on l'encadre avant/après car il change)
    def test_add_passage_super_abonne_date_par_defaut(self):
        avant = datetime.now()
        self.voiture.addPassageSuperAbonne()
        apres = datetime.now()
        self.assertTrue(avant <= self.voiture.mesPassagesSuperAbonne[0] <= apres)

    # --- nbPassages : un passage = un placement qui n'est pas un retour de service, ou une entrée de super-abonné
    def placement_de_test(self, retour=False):                          # petit outil : un placement rangé à la main
        placement = Placement(self.voiture, self.place)
        placement.retourService = retour
        self.voiture.mesPlacements.append(placement)

    # cas limite : une voiture neuve n'a aucun passage
    def test_nb_passages_voiture_neuve(self):
        self.assertEqual(self.voiture.nbPassages, 0)

    # cas normal : un placement normal fait un passage
    def test_nb_passages_un_placement(self):
        self.placement_de_test()
        self.assertEqual(self.voiture.nbPassages, 1)

    # règle : le placement d'un retour de service n'est pas un passage de plus
    def test_nb_passages_ignore_le_retour_de_service(self):
        self.placement_de_test()
        self.placement_de_test(retour=True)
        self.assertEqual(self.voiture.nbPassages, 1)

    # cas normal : deux placements normaux font deux passages
    def test_nb_passages_deux_placements_normaux(self):
        self.placement_de_test()
        self.placement_de_test()
        self.assertEqual(self.voiture.nbPassages, 2)

    # règle : chaque entrée de super-abonné fait un passage, sans placement
    def test_nb_passages_compte_les_entrees_de_super_abonne(self):
        self.voiture.addPassageSuperAbonne()
        self.voiture.addPassageSuperAbonne()
        self.assertEqual(self.voiture.nbPassages, 2)
        self.assertEqual(self.voiture.mesPlacements, [])

    # cas particulier de la Partie 0 : deux voitures sont deux objets, reconnues par leur immatriculation
    def test_deux_voitures_distinctes(self):
        autre = Voiture("EF-456-GH", 1.4, 4.0)
        self.assertEqual((autre.immatriculation, autre.hauteur, autre.longueur), ("EF-456-GH", 1.4, 4.0))
        self.assertEqual(self.voiture.immatriculation, "AB-123-CD")        # la première n'a pas changé

    # cas normal : le placement est rangé dans l'historique et la voiture passe dans le parking
    def test_add_placement_nominal(self):
        p = Placement(self.voiture, self.place)
        self.voiture.addPlacementV(p)
        self.assertIn(p, self.voiture.mesPlacements)
        self.assertIs(self.voiture.placementEnCours(), p)
        self.assertTrue(self.voiture.estDansParking)

    # cas limite : un second placement ferme le premier, mais les deux restent dans l'historique
    def test_add_placement_remplace_le_placement_en_cours(self):
        ancien = Placement(self.voiture, self.place)
        nouveau = Placement(self.voiture, Place(2, "A", 5.0, 2.0))  # sur une autre place
        self.voiture.addPlacementV(ancien)
        self.voiture.addPlacementV(nouveau)
        self.assertFalse(ancien.estEnCours)
        self.assertTrue(nouveau.estEnCours)
        self.assertIs(self.voiture.placementEnCours(), nouveau)
        self.assertEqual(len(self.voiture.mesPlacements), 2)

    # outil (pas un test) : gare la voiture en A1, puis la déplace en B2, dans un vrai parking
    def deplacer_de_a1_vers_b2(self):
        Parking.reset()                                    # le parking est un singleton : on repart de zéro
        self.addCleanup(Parking.reset)                     # et on le remet à zéro après le test
        parking = Parking(nbNiveaux=2, nbPlacesParNiveau=2)    # places A1, A2, B1, B2
        a1, b2 = parking.mesPlaces[0], parking.mesPlaces[3]
        premier = Placement(self.voiture, a1)
        a1.addPlacementP(premier)
        self.voiture.addPlacementV(premier)
        libres_avant = parking.nbPlacesLibres              # nombre de places libres avant le déplacement
        second = Placement(self.voiture, b2)
        b2.addPlacementP(second)
        self.voiture.addPlacementV(second)
        return parking, a1, b2, premier, libres_avant

    # cas normal : après un déplacement, l'ancienne place est libérée et l'ancien placement est daté
    def test_deplacement_libere_l_ancienne_place(self):
        _, a1, _, premier, _ = self.deplacer_de_a1_vers_b2()
        self.assertTrue(a1.estLibre)
        self.assertFalse(premier.estEnCours)
        self.assertIsNotNone(premier.dateFin)

    # cas normal : la voiture est toujours dans le parking, maintenant en B2
    def test_deplacement_voiture_toujours_dans_le_parking(self):
        _, _, b2, _, _ = self.deplacer_de_a1_vers_b2()
        self.assertTrue(self.voiture.estDansParking)
        self.assertIs(self.voiture.placementEnCours().place, b2)
        self.assertFalse(b2.estLibre)

    # règle : une seule voiture, donc le nombre de places libres ne change pas
    def test_deplacement_ne_change_pas_le_nombre_de_places_libres(self):
        parking, _, _, _, libres_avant = self.deplacer_de_a1_vers_b2()
        self.assertEqual(parking.nbPlacesLibres, libres_avant)

    # cas d'erreur : on refuse None et la voiture ne change pas d'état
    def test_add_placement_none_refuse(self):
        # assertRaises : le bloc doit lever une ValueError, sinon le test échoue
        with self.assertRaises(ValueError):
            self.voiture.addPlacementV(None)
        self.assertFalse(self.voiture.estDansParking)

if __name__ == "__main__":  # permet aussi de lancer ce fichier seul
    unittest.main()
