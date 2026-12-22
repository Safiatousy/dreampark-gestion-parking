"""Tests unitaires de la classe Placement.

Auteurs : Safiatou Sy
"""

import unittest                 # module de tests
from datetime import datetime   # pour fabriquer des dates dans les tests

from model.place import Place          # on utilise une vraie place...
from model.placement import Placement  # ...la classe à tester...
from model.voiture import Voiture      # ...et une vraie voiture (pas de faux objets : ces classes sont simples)


class TestPlacement(unittest.TestCase):

    def setUp(self):  # avant chaque test : une voiture et une place neuves
        self.voiture = Voiture("AB-123-CD", 1.5, 4.2)
        self.place = Place(1, "A", 5.0, 2.0)

    # cas normal : avec une date donnée, le placement la garde et il est en cours, sans date de fin
    def test_creation_placement(self):
        debut = datetime(2026, 11, 13, 10, 0)  # une date précise : 13/11/2026 à 10h00
        p = Placement(self.voiture, self.place, debut)
        self.assertIs(p.voiture, self.voiture)  # assertIs : c'est EXACTEMENT cet objet
        self.assertIs(p.place, self.place)
        self.assertEqual(p.dateDebut, debut)
        self.assertIsNone(p.dateFin)
        self.assertTrue(p.estEnCours)

    # cas normal : un placement neuf n'est pas un retour de service
    def test_retour_service_faux_par_defaut(self):
        self.assertFalse(Placement(self.voiture, self.place).retourService)

    # cas limite : sans date donnée, on prend l'instant présent (on l'encadre avant/après car il change)
    def test_date_debut_par_defaut(self):
        avant = datetime.now()
        p = Placement(self.voiture, self.place)
        apres = datetime.now()
        self.assertTrue(avant <= p.dateDebut <= apres)

    # règle de conception : créer un Placement ne relie rien, c'est le Teleporteur qui s'en charge
    def test_constructeur_ne_modifie_ni_voiture_ni_place(self):
        Placement(self.voiture, self.place)
        self.assertTrue(self.place.estLibre)
        self.assertFalse(self.voiture.estDansParking)


class TestPartirPlace(unittest.TestCase):

    def setUp(self):
        # on reproduit ce que fait le Teleporteur à l'entrée : un vrai placement, relié des deux côtés
        self.voiture = Voiture("AB-123-CD", 1.5, 4.0)
        self.place = Place(1, "A", 4.5, 1.8)
        self.placement = Placement(self.voiture, self.place)
        self.place.addPlacementP(self.placement)
        self.voiture.addPlacementV(self.placement)

    # cas normal : partirPlace répond True au premier départ
    def test_renvoie_true_la_premiere_fois(self):
        self.assertTrue(self.placement.partirPlace())

    # cas normal : le placement est terminé
    def test_le_placement_n_est_plus_en_cours(self):
        self.placement.partirPlace()
        self.assertFalse(self.placement.estEnCours)

    # cas normal : le départ est daté, après la date de début
    def test_la_date_de_fin_est_renseignee(self):
        self.assertIsNone(self.placement.dateFin)      # vide avant le départ
        self.placement.partirPlace()
        self.assertIsNotNone(self.placement.dateFin)
        self.assertGreaterEqual(self.placement.dateFin, self.placement.dateDebut)

    # cas normal : la place est libérée
    def test_la_place_redevient_libre(self):
        self.assertFalse(self.place.estLibre)          # occupée avant
        self.placement.partirPlace()
        self.assertTrue(self.place.estLibre)

    # cas normal : la voiture est dehors, sans placement en cours
    def test_la_voiture_n_est_plus_dans_le_parking(self):
        self.placement.partirPlace()
        self.assertFalse(self.voiture.estDansParking)
        self.assertIsNone(self.voiture.placementEnCours())

    # règle : la place et la voiture gardent le placement terminé
    def test_l_historique_est_conserve(self):
        self.placement.partirPlace()
        self.assertIn(self.placement, self.place.mesPlacements)
        self.assertIn(self.placement, self.voiture.mesPlacements)

    # cas limite : un second départ ne change rien
    def test_deuxieme_appel_renvoie_false_et_ne_change_rien(self):
        self.placement.partirPlace()
        premiereFin = self.placement.dateFin
        self.assertFalse(self.placement.partirPlace())
        self.assertEqual(self.placement.dateFin, premiereFin)

    # cas normal : la place libérée accepte un autre placement
    def test_la_place_liberee_peut_etre_reutilisee(self):
        self.placement.partirPlace()
        autre = Placement(Voiture("ZZ-999-ZZ", 1.5, 4.0), self.place)
        self.assertTrue(self.place.addPlacementP(autre))

    # cas limite : un ancien placement ne sort pas une voiture garée ailleurs
    def test_un_vieux_placement_ne_sort_pas_la_voiture_garee_ailleurs(self):
        placeB = Place(2, "B", 5.0, 2.0)
        nouveau = Placement(self.voiture, placeB)
        placeB.addPlacementP(nouveau)
        self.voiture.addPlacementV(nouveau)    # ferme l'ancien placement
        self.assertFalse(self.placement.partirPlace())
        self.assertTrue(self.voiture.estDansParking)


if __name__ == "__main__":
    unittest.main()