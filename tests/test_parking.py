"""Tests unitaires de la classe Parking.

Auteurs : Safiatou Sy
"""

import unittest  # module de tests

from model.parking import Parking  # la classe à tester
from model.place import Place      # vraies places, créées à la main dans chaque test
from model.placement import Placement  # pour occuper des places
from model.voiture import Voiture      # pour chercher une place pour une voiture
from model.abonnement import Abonnement  # pour créer des offres d'abonnement

class TestParking(unittest.TestCase):

    def setUp(self):
        # Parking est un singleton : sans reset, un test hériterait des places du test précédent
        Parking.reset()
        self.parking = Parking(nbNiveaux=0)  # 0 niveau : un parking vide, qu'on remplit à la main avec ajouterPlace
        self.voiture = Voiture("AB-123-CD", 1.5, 4.2)  # voiture d'exemple : 1,5 m de haut, 4,2 m de long

    def tearDown(self):
        Parking.reset()  # on ne laisse pas notre parking aux autres fichiers de tests

    # cas normal : deux Parking() donnent le même objet (c'est le principe du singleton)
    def test_singleton(self):
        self.assertIs(Parking(), Parking())
        self.assertIs(Parking(), self.parking)

    # cas limite : un second Parking(...) ne reconfigure pas le parking existant
    def test_parametres_ignores_apres_la_premiere_creation(self):
        autre = Parking(nbNiveaux=5)
        self.assertIs(autre, self.parking)
        self.assertEqual(autre.nbNiveaux, 0)

    # cas normal : ajouterPlace range la place dans le parking
    def test_ajouter_place(self):
        place = Place(1, "A", 5.0, 2.0)
        self.parking.ajouterPlace(place)
        self.assertEqual(self.parking.mesPlaces, [place])

    # on vérifie que reset sert bien : après reset, on obtient un autre parking
    def test_reset_donne_un_nouveau_parking(self):
        ancien = self.parking
        Parking.reset()
        nouveau = Parking()
        self.assertIsNot(ancien, nouveau)
    def occuper(self, place):  # outil du test (ce n'est pas un test) : rend une place occupée
        place.addPlacementP(Placement(Voiture("XX-000-XX", 1.0, 3.0), place))

    # cas normal : le compteur baisse quand une place est occupée
    def test_nb_places_libres(self):
        for numero in (1, 2, 3):
            self.parking.ajouterPlace(Place(numero, "A", 5.0, 2.0))
        self.assertEqual(self.parking.nbPlacesLibres, 3)
        self.occuper(self.parking.mesPlaces[0])
        self.assertEqual(self.parking.nbPlacesLibres, 2)

    # cas normal : une place libre assez grande est trouvée
    def test_rechercher_place_compatible(self):
        place = Place(1, "A", 5.0, 2.0)                          # 5 m x 2 m : assez grande
        self.parking.ajouterPlace(place)
        self.assertIs(self.parking.rechercherPlace(self.voiture), place)

    # règle : chercher une place ne l'occupe pas (c'est le Teleporteur qui l'occupe)
    def test_rechercher_place_ne_modifie_rien(self):
        place = Place(1, "A", 5.0, 2.0)
        self.parking.ajouterPlace(place)
        self.parking.rechercherPlace(self.voiture)
        self.assertTrue(place.estLibre)

    # règle : quand plusieurs places conviennent, on prend la première (A1 avant A2)
    def test_rechercher_place_prend_la_premiere_compatible(self):
        a1 = Place(1, "A", 5.0, 2.0)
        a2 = Place(2, "A", 5.0, 2.0)
        self.parking.ajouterPlace(a1)
        self.parking.ajouterPlace(a2)
        self.assertIs(self.parking.rechercherPlace(self.voiture), a1)

    # cas normal : une place occupée est ignorée, on prend la suivante
    def test_rechercher_place_saute_les_places_occupees(self):
        occupee = Place(1, "A", 5.0, 2.0)
        libre = Place(2, "A", 5.0, 2.0)
        self.parking.ajouterPlace(occupee)
        self.parking.ajouterPlace(libre)
        self.occuper(occupee)
        self.assertIs(self.parking.rechercherPlace(self.voiture), libre)

    # cas limite : place libre mais trop courte, la voiture ne rentre pas
    def test_rechercher_place_trop_courte(self):
        self.parking.ajouterPlace(Place(1, "A", 4.0, 2.0))      # 4 m < 4,2 m : trop courte
        self.assertIsNone(self.parking.rechercherPlace(self.voiture))

    # cas limite : place libre mais trop basse
    def test_rechercher_place_trop_basse(self):
        self.parking.ajouterPlace(Place(1, "A", 5.0, 1.4))      # 1,4 m < 1,5 m : trop basse
        self.assertIsNone(self.parking.rechercherPlace(self.voiture))

    # cas limite : dimensions égales à celles de la voiture, ça doit passer (c'est le >=)
    def test_rechercher_place_dimensions_exactes(self):
        place = Place(1, "A", 4.2, 1.5)                          # exactement les dimensions de la voiture
        self.parking.ajouterPlace(place)
        self.assertIs(self.parking.rechercherPlace(self.voiture), place)

    # cas limite : parking plein, aucune place libre
    def test_rechercher_place_parking_plein(self):
        place = Place(1, "A", 5.0, 2.0)
        self.parking.ajouterPlace(place)
        self.occuper(place)
        self.assertIsNone(self.parking.rechercherPlace(self.voiture))

    # cas distinct de « parking plein » : il reste des places libres mais aucune n'est assez grande
    def test_places_libres_mais_aucune_compatible(self):
        self.parking.ajouterPlace(Place(1, "A", 3.0, 1.2))      # libre, mais trop petite
        self.assertEqual(self.parking.nbPlacesLibres, 1)       # le parking n'est PAS plein
        self.assertIsNone(self.parking.rechercherPlace(self.voiture))  # mais rien ne convient

    # cas normal : le compte par niveau ne mélange pas les niveaux
    def test_nb_places_libres_par_niveau(self):
        for numero in (1, 2, 3):
            self.parking.ajouterPlace(Place(numero, "A", 5.0, 2.0))  # trois places au niveau A
        self.parking.ajouterPlace(Place(1, "B", 5.0, 2.0))           # une place au niveau B
        self.occuper(self.parking.mesPlaces[0])                      # on occupe A1
        self.assertEqual(self.parking.NbPlacesLibresParNiveau("A"), 2)
        self.assertEqual(self.parking.NbPlacesLibresParNiveau("B"), 1)
        self.assertEqual(self.parking.nbPlacesLibres, 3)

    # cas limite : un niveau qui n'existe pas donne 0, pas d'erreur
    def test_nb_places_libres_niveau_inexistant(self):
        self.parking.ajouterPlace(Place(1, "A", 5.0, 2.0))
        self.assertEqual(self.parking.NbPlacesLibresParNiveau("Z"), 0)

    # cas normal : une offre ajoutée se retrouve dans la liste du parking
    def test_add_abonnement(self):
        ab = Abonnement("Formule Classique", 30.0)
        self.parking.addAbonnement(ab)
        self.assertEqual(self.parking.mesAbonnements, [ab])

    # cas particulier de la Partie 0 : même libellé, la nouvelle offre remplace l'ancienne (pas de doublon)
    def test_add_abonnement_meme_libelle_est_remplace(self):
        ancien = Abonnement("Formule Classique", 30.0)
        nouveau = Abonnement("Formule Classique", 35.0)          # même libellé, autre prix
        self.parking.addAbonnement(ancien)
        self.parking.addAbonnement(nouveau)
        self.assertEqual(self.parking.mesAbonnements, [nouveau])

    # cas normal : deux libellés différents sont deux offres différentes, on garde les deux
    def test_add_abonnement_libelles_differents(self):
        self.parking.addAbonnement(Abonnement("Jour", 20.0))
        self.parking.addAbonnement(Abonnement("Nuit", 15.0))
        self.assertEqual(len(self.parking.mesAbonnements), 2)
    # cas normal : un Parking() avec les valeurs par défaut fabrique ses 30 places tout seul
    def test_creation_automatique_des_places(self):
        Parking.reset()                                # on veut un parking neuf, avec ses valeurs par défaut
        parking = Parking()                            # 3 niveaux de 10 places
        self.assertEqual(len(parking.mesPlaces), 30)
        self.assertEqual(parking.nbPlacesLibres, 30)
        self.assertEqual(parking.mesPlaces[0].idPlace, "A1")
        self.assertEqual(parking.mesPlaces[-1].idPlace, "C10")  # -1 = dernier élément de la liste

    # notre règle : toutes les places d'un même niveau ont les mêmes dimensions
    def test_places_d_un_meme_niveau_ont_les_memes_dimensions(self):
        Parking.reset()
        parking = Parking()
        for niveau in ("A", "B", "C"):
            # un set ne garde qu'un exemplaire de chaque valeur : on collecte les paires (longueur, hauteur)
            dimensions = {(p.longueur, p.hauteur) for p in parking.mesPlaces if p.niveau == niveau}
            self.assertEqual(len(dimensions), 1)       # une seule paire différente par niveau

    # règle : aucun identifiant de place n'apparaît deux fois
    def test_identifiants_uniques(self):
        Parking.reset()
        parking = Parking()
        identifiants = [p.idPlace for p in parking.mesPlaces]
        self.assertEqual(len(identifiants), len(set(identifiants)))  # sans doublon, la liste et le set ont la même taille


if __name__ == "__main__":
    unittest.main()
