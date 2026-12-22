"""Tests unitaires de la classe Statistiques.

Auteur : Safiatou Sy
"""

import unittest
from datetime import date, timedelta

from model.abonnement import Abonnement
from model.client import Client
from model.parking import Parking
from model.place import Place
from model.statistiques import Statistiques
from model.teleporteur import Teleporteur


class TestStatistiques(unittest.TestCase):

    def setUp(self):
        Parking.reset()                          # Parking est un singleton : on repart d'un parking neuf
        self.parking = Parking(nbNiveaux=0)      # sans place au départ : le test ajoute les siennes
        self.placeA = Place(1, "A", 5.0, 2.0)
        self.placeB = Place(1, "B", 5.0, 2.0)
        self.parking.ajouterPlace(self.placeA)
        self.parking.ajouterPlace(self.placeB)
        self.tel = Teleporteur()                 # le vrai téléporteur crée les vrais placements
        self.clients = []                        # la liste que Statistiques étudie
        self.stats = Statistiques(self.parking, self.clients)

    def tearDown(self):
        Parking.reset()

    def nouveau_client(self, idClient, nom):     # petit outil : un client déjà dans la liste étudiée
        client = Client(idClient, nom, "Toulouse")
        self.clients.append(client)
        return client

    def passage(self, voiture, place):           # petit outil : un passage complet, entrée puis sortie
        self.tel.teleporterVoiture(voiture, place)
        voiture.placementEnCours().partirPlace()    # la place est libre pour le passage suivant

    def retour_de_service(self, voiture, place): # petit outil : un retour après maintenance (pas un passage)
        placement = self.tel.teleporterVoiture(voiture, place)
        placement.retourService = True
        placement.partirPlace()

    def abonner(self, client):                   # petit outil : un abonné simple (pas pack garantie)
        client.sAbonner(Abonnement("Jour", 20.0))

    # --- constructeur --------------------------------------------------------
    # cas normal : Statistiques garde le parking et la liste des clients
    def test_creation_garde_parking_et_clients(self):
        self.assertIs(self.stats.monParking, self.parking)
        self.assertIs(self.stats.mesClients, self.clients)

    # cas limite : sans parking ou sans liste de clients, on refuse
    def test_creation_refuse_none(self):
        with self.assertRaises(ValueError):
            Statistiques(None, [])
        with self.assertRaises(ValueError):
            Statistiques(self.parking, None)

    # règle : les chiffres sont recalculés à chaque appel, donc un passage ajouté plus tard est vu
    def test_les_chiffres_suivent_les_nouveaux_passages(self):
        client = self.nouveau_client(1, "Awa")
        voiture = client.nouvelleVoiture("AB-123-CD", 1.5, 4.2)
        self.assertEqual(self.stats.passagesParVoiture(), {})                  # avant
        self.passage(voiture, self.placeA)
        self.assertEqual(self.stats.passagesParVoiture(), {"AB-123-CD": 1})    # après

    # --- passagesParVoiture --------------------------------------------------
    # cas limite : aucun client, dictionnaire vide
    def test_par_voiture_aucun_client(self):
        self.assertEqual(self.stats.passagesParVoiture(), {})

    # cas limite : des voitures mais aucun passage, dictionnaire vide
    def test_par_voiture_aucun_passage(self):
        self.nouveau_client(1, "Awa").nouvelleVoiture("AB-123-CD", 1.5, 4.2)
        self.assertEqual(self.stats.passagesParVoiture(), {})

    # cas normal : une voiture qui passe deux fois
    def test_par_voiture_deux_passages(self):
        voiture = self.nouveau_client(1, "Awa").nouvelleVoiture("AB-123-CD", 1.5, 4.2)
        self.passage(voiture, self.placeA)
        self.passage(voiture, self.placeA)
        self.assertEqual(self.stats.passagesParVoiture(), {"AB-123-CD": 2})

    # cas normal : plusieurs voitures de plusieurs clients ; celle sans passage n'apparaît pas
    def test_par_voiture_plusieurs_voitures(self):
        v1 = self.nouveau_client(1, "Awa").nouvelleVoiture("AB-123-CD", 1.5, 4.2)
        v2 = self.nouveau_client(2, "Bob").nouvelleVoiture("EF-456-GH", 1.4, 4.0)
        self.nouveau_client(3, "Chloé").nouvelleVoiture("IJ-789-KL", 1.4, 4.0)   # jamais entrée
        self.passage(v1, self.placeA)
        self.passage(v2, self.placeA)
        self.passage(v2, self.placeB)
        self.assertEqual(self.stats.passagesParVoiture(), {"AB-123-CD": 1, "EF-456-GH": 2})

    # cas limite : la même plaque chez deux clients (cas rare accepté) : les passages s'additionnent
    def test_par_voiture_meme_plaque_deux_clients(self):
        v1 = self.nouveau_client(1, "Awa").nouvelleVoiture("AB-123-CD", 1.5, 4.2)
        v2 = self.nouveau_client(2, "Bob").nouvelleVoiture("AB-123-CD", 1.5, 4.2)
        self.passage(v1, self.placeA)
        self.passage(v2, self.placeA)
        self.assertEqual(self.stats.passagesParVoiture(), {"AB-123-CD": 2})

    # règle : un retour après maintenance n'est pas un passage
    def test_par_voiture_retour_de_service_exclu(self):
        voiture = self.nouveau_client(1, "Awa").nouvelleVoiture("AB-123-CD", 1.5, 4.2)
        self.passage(voiture, self.placeA)
        self.retour_de_service(voiture, self.placeA)
        self.assertEqual(self.stats.passagesParVoiture(), {"AB-123-CD": 1})

    # règle : l'entrée d'un super-abonné (sans Placement) est comptée
    def test_par_voiture_super_abonne_compte(self):
        voiture = self.nouveau_client(1, "Awa").nouvelleVoiture("AB-123-CD", 1.5, 4.2)
        voiture.addPassageSuperAbonne()
        self.assertEqual(self.stats.passagesParVoiture(), {"AB-123-CD": 1})

    # --- passagesParClient ---------------------------------------------------
    # cas limite : aucun passage, dictionnaire vide
    def test_par_client_aucun_passage(self):
        self.nouveau_client(1, "Awa").nouvelleVoiture("AB-123-CD", 1.5, 4.2)
        self.assertEqual(self.stats.passagesParClient(), {})

    # cas normal : un client avec deux voitures, la clé contient le nom et l'identifiant
    def test_par_client_somme_de_ses_voitures(self):
        client = self.nouveau_client(1, "Awa")
        v1 = client.nouvelleVoiture("AB-123-CD", 1.5, 4.2)
        v2 = client.nouvelleVoiture("EF-456-GH", 1.4, 4.0)
        self.passage(v1, self.placeA)
        self.passage(v2, self.placeA)
        self.passage(v2, self.placeB)
        self.assertEqual(self.stats.passagesParClient(), {"Awa (n°1)": 3})

    # cas limite : deux clients de même nom restent deux clés (grâce à l'identifiant)
    def test_par_client_meme_nom_deux_cles(self):
        v1 = self.nouveau_client(1, "Martin").nouvelleVoiture("AB-123-CD", 1.5, 4.2)
        v2 = self.nouveau_client(2, "Martin").nouvelleVoiture("EF-456-GH", 1.4, 4.0)
        self.passage(v1, self.placeA)
        self.passage(v2, self.placeA)
        self.assertEqual(self.stats.passagesParClient(), {"Martin (n°1)": 1, "Martin (n°2)": 1})

    # --- passagesParNiveau ---------------------------------------------------
    # cas limite : aucun passage, dictionnaire vide
    def test_par_niveau_aucun_passage(self):
        self.assertEqual(self.stats.passagesParNiveau(), {})

    # cas normal : les passages sont comptés niveau par niveau
    def test_par_niveau_compte_chaque_niveau(self):
        v1 = self.nouveau_client(1, "Awa").nouvelleVoiture("AB-123-CD", 1.5, 4.2)
        v2 = self.nouveau_client(2, "Bob").nouvelleVoiture("EF-456-GH", 1.4, 4.0)
        self.passage(v1, self.placeA)
        self.passage(v1, self.placeA)
        self.passage(v2, self.placeB)
        self.assertEqual(self.stats.passagesParNiveau(), {"A": 2, "B": 1})

    # règle : un retour de service n'est pas compté (même règle que par voiture)
    def test_par_niveau_retour_de_service_exclu(self):
        voiture = self.nouveau_client(1, "Awa").nouvelleVoiture("AB-123-CD", 1.5, 4.2)
        self.passage(voiture, self.placeA)
        self.retour_de_service(voiture, self.placeA)
        self.assertEqual(self.stats.passagesParNiveau(), {"A": 1})

    # règle : un super-abonné n'a pas de place, donc pas de niveau
    def test_par_niveau_super_abonne_absent(self):
        voiture = self.nouveau_client(1, "Awa").nouvelleVoiture("AB-123-CD", 1.5, 4.2)
        voiture.addPassageSuperAbonne()
        self.assertEqual(self.stats.passagesParNiveau(), {})

    # cohérence : sans super-abonné, le total par niveau égale le total par voiture
    def test_par_niveau_total_egal_total_par_voiture(self):
        v1 = self.nouveau_client(1, "Awa").nouvelleVoiture("AB-123-CD", 1.5, 4.2)
        v2 = self.nouveau_client(2, "Bob").nouvelleVoiture("EF-456-GH", 1.4, 4.0)
        self.passage(v1, self.placeA)
        self.passage(v1, self.placeB)
        self.passage(v2, self.placeA)
        self.retour_de_service(v2, self.placeB)
        self.assertEqual(sum(self.stats.passagesParNiveau().values()),
                         sum(self.stats.passagesParVoiture().values()))

    # --- activiteParService --------------------------------------------------
    # cas limite : aucun service demandé, dictionnaire vide
    def test_par_service_aucun_service(self):
        self.nouveau_client(1, "Awa")
        self.assertEqual(self.stats.activiteParService(), {})

    # cas normal : les trois services sont comptés, chacun sous son nom
    def test_par_service_compte_chaque_service(self):
        client = self.nouveau_client(1, "Awa")
        self.abonner(client)
        client.demanderMaintenance()
        client.demanderMaintenance()
        client.demanderEntretien()
        client.demanderLivraison(date.today() + timedelta(days=1), 10, "1 rue X, Toulouse")
        self.assertEqual(self.stats.activiteParService(),
                         {"Maintenance": 2, "Entretien": 1, "Livraison": 1})

    # cas limite : seuls les services demandés apparaissent
    def test_par_service_services_jamais_demandes_absents(self):
        client = self.nouveau_client(1, "Awa")
        self.abonner(client)
        client.demanderEntretien()
        self.assertEqual(self.stats.activiteParService(), {"Entretien": 1})

    # règle : la demande refusée d'un client classique n'est pas enregistrée, donc pas comptée
    def test_par_service_demande_refusee_non_comptee(self):
        client = self.nouveau_client(1, "Awa")          # classique : service refusé
        client.demanderMaintenance()
        self.assertEqual(self.stats.activiteParService(), {})

    # règle : les services de plusieurs clients s'additionnent
    def test_par_service_plusieurs_clients(self):
        for idClient, nom in ((1, "Awa"), (2, "Bob")):
            client = self.nouveau_client(idClient, nom)
            self.abonner(client)
            client.demanderMaintenance()
        self.assertEqual(self.stats.activiteParService(), {"Maintenance": 2})

    # --- clientsReguliers ----------------------------------------------------
    # cas limite : aucun client, dictionnaire vide
    def test_reguliers_aucun_client(self):
        self.assertEqual(self.stats.clientsReguliers(), {})

    # cas normal : seuil par défaut 3, 3 passages comptent, 2 ne comptent pas
    def test_reguliers_seuil_par_defaut(self):
        v1 = self.nouveau_client(1, "Awa").nouvelleVoiture("AB-123-CD", 1.5, 4.2)
        v2 = self.nouveau_client(2, "Bob").nouvelleVoiture("EF-456-GH", 1.4, 4.0)
        for _ in range(3):
            self.passage(v1, self.placeA)
        for _ in range(2):
            self.passage(v2, self.placeA)
        self.assertEqual(self.stats.clientsReguliers(), {"Awa (n°1)": 3})

    # règle : un abonné n'est pas retenu, même au-dessus du seuil
    def test_reguliers_abonne_exclu(self):
        client = self.nouveau_client(1, "Awa")
        voiture = client.nouvelleVoiture("AB-123-CD", 1.5, 4.2)
        for _ in range(4):
            self.passage(voiture, self.placeA)
        self.abonner(client)
        self.assertEqual(self.stats.clientsReguliers(), {})

    # cas normal : le seuil peut être choisi
    def test_reguliers_seuil_personnalise(self):
        voiture = self.nouveau_client(1, "Awa").nouvelleVoiture("AB-123-CD", 1.5, 4.2)
        self.passage(voiture, self.placeA)
        self.passage(voiture, self.placeA)
        self.assertEqual(self.stats.clientsReguliers(seuil=2), {"Awa (n°1)": 2})
        self.assertEqual(self.stats.clientsReguliers(seuil=3), {})

    # cas limite : un seuil impossible est refusé
    def test_reguliers_seuil_invalide(self):
        for seuil in (0, -1, "3", 2.5):
            with self.assertRaises(ValueError):
                self.stats.clientsReguliers(seuil)


if __name__ == "__main__":
    unittest.main()