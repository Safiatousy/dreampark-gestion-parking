"""Tests du dépôt SQLite : les tables de notre base de données sont créées.

Auteur : Salim Hadji Houssam
"""

import sqlite3
import unittest
from datetime import date, datetime
from persistance.sqlite_depot import SqliteDepot
from model.client import Client
from model.parking import Parking
from model.abonnement import Abonnement
from model.teleporteur import Teleporteur
from model.voiturier import Voiturier



class TestCreationTables(unittest.TestCase):
    """Vérifie que la base contient les tables attendues dès sa création."""

    def test_les_tables_client_et_voiture_existent(self):
        """Une base neuve possède les tables client et voiture."""
        depot = SqliteDepot(":memory:")
        # sqlite_master est la table interne de SQLite qui liste toutes les tables
        lignes = depot.connexion.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'").fetchall()
        noms = {ligne[0] for ligne in lignes}
        self.assertIn("client", noms)
        self.assertIn("voiture", noms)
        depot.fermer()



class TestAllerRetourClientsVoitures(unittest.TestCase):
    """Enregistrer puis recharger doit redonner les mêmes clients et les mêmes voitures."""

    def setUp(self):
        """Chaque test a sa base en mémoire et un parking neuf (le parking est un singleton)."""
        Parking.reset()
        self.parking = Parking()
        self.depot = SqliteDepot(":memory:")

    def tearDown(self):
        """Ferme la base et oublie le parking pour les autres tests."""
        self.depot.fermer()
        Parking.reset()

    def test_un_client_et_ses_voitures_reviennent_identiques(self):
        """Nom, adresse, dimensions, état dans le parking et propriétaire sont conservés."""
        awa = Client(1, "Awa Diallo", "3 rue Matabiau")
        awa.nouvelleVoiture("AB-123-CD", 1.45, 4.05)
        garee = awa.nouvelleVoiture("ZZ-999-ZZ", 1.6, 4.4)
        garee.estDansParking = True
        self.depot.enregistrer(self.parking, [awa])

        recharges = []
        self.depot.charger(self.parking, recharges)

        self.assertEqual(len(recharges), 1)
        client = recharges[0]
        self.assertEqual((client.idClient, client.nom, client.adresse),
                         (1, "Awa Diallo", "3 rue Matabiau"))
        self.assertEqual([v.immatriculation for v in client.mesVoitures],
                         ["AB-123-CD", "ZZ-999-ZZ"])
        self.assertEqual((client.mesVoitures[0].hauteur, client.mesVoitures[0].longueur), (1.45, 4.05))
        self.assertFalse(client.mesVoitures[0].estDansParking)
        self.assertTrue(client.mesVoitures[1].estDansParking)
        self.assertIs(client.mesVoitures[0].proprietaire, client)

    def test_charger_remplace_le_contenu_de_la_liste(self):
        """La liste reçue est vidée puis remplie : c'est la même liste qui est utilisée après."""
        self.depot.enregistrer(self.parking, [Client(1, "Awa Diallo", "3 rue Matabiau")])
        liste = [Client(99, "Intrus", "nulle part")]

        self.depot.charger(self.parking, liste)

        self.assertEqual([c.idClient for c in liste], [1])


    def test_abonnement_et_contrat_reviennent(self):
        """Une super-abonnée garde son offre, son prix et la date de début de son contrat."""
        offre = Abonnement("Pack Garantie", 150.0, estPackGar=True)
        self.parking.addAbonnement(offre)
        awa = Client(1, "Awa Diallo", "3 rue Matabiau")
        awa.sAbonner(offre)
        self.depot.enregistrer(self.parking, [awa])

        # on repart d'un parking neuf, comme après un nouveau lancement
        Parking.reset()
        neuf = Parking()
        recharges = []
        self.depot.charger(neuf, recharges)

        client = recharges[0]
        self.assertTrue(client.estAbonne)          # recalculé à partir de monAbonnement
        self.assertTrue(client.estSuperAbonne)
        self.assertEqual((client.monAbonnement.libelle, client.monAbonnement.prix),
                         ("Pack Garantie", 150.0))
        self.assertTrue(client.monContrat.estEnCours)
        self.assertEqual(client.monContrat.dateDebut, awa.monContrat.dateDebut)
        self.assertIs(client.monAbonnement, neuf.mesAbonnements[0])
    def test_les_passages_super_abonne_reviennent(self):
        """Les dates d'entrée d'un super-abonné sont conservées, et nbPassages les compte."""
        carole = Client(3, "Carole", "1 quai Garonne")
        voiture = carole.nouvelleVoiture("CC-333-CC", 1.5, 4.2)
        voiture.addPassageSuperAbonne(datetime(2026, 12, 1, 9, 30))
        voiture.addPassageSuperAbonne(datetime(2026, 12, 2, 18, 0))
        self.depot.enregistrer(self.parking, [carole])

        recharges = []
        self.depot.charger(self.parking, recharges)

        rechargee = recharges[0].mesVoitures[0]
        self.assertEqual(rechargee.mesPassagesSuperAbonne,
                         [datetime(2026, 12, 1, 9, 30), datetime(2026, 12, 2, 18, 0)])
        self.assertEqual(rechargee.nbPassages, 2)

    def test_les_placements_et_les_places_reviennent(self):
        """Les placements terminés et en cours reviennent, et la place occupée le reste."""
        awa = Client(1, "Awa Diallo", "3 rue Matabiau")
        sortie = awa.nouvelleVoiture("AB-123-CD", 1.45, 4.05)
        garee = awa.nouvelleVoiture("ZZ-999-ZZ", 1.5, 4.2)
        teleporteur = Teleporteur()
        teleporteur.teleporterVoiture(sortie, self.parking.rechercherPlace(sortie))
        teleporteur.teleporterVoitureSortie(sortie)
        teleporteur.teleporterVoiture(garee, self.parking.rechercherPlace(garee))
        ancien = sortie.mesPlacements[0]
        self.depot.enregistrer(self.parking, [awa])

        Parking.reset()
        neuf = Parking()
        recharges = []
        self.depot.charger(neuf, recharges)

        sortieRechargee, gareeRechargee = recharges[0].mesVoitures
        self.assertFalse(sortieRechargee.estDansParking)
        self.assertEqual(len(sortieRechargee.mesPlacements), 1)
        self.assertFalse(sortieRechargee.mesPlacements[0].estEnCours)
        self.assertEqual((sortieRechargee.mesPlacements[0].dateDebut, sortieRechargee.mesPlacements[0].dateFin),
                         (ancien.dateDebut, ancien.dateFin))
        self.assertTrue(gareeRechargee.estDansParking)
        self.assertEqual(len(gareeRechargee.mesPlacements), 1)
        self.assertTrue(gareeRechargee.mesPlacements[0].estEnCours)
        self.assertEqual(gareeRechargee.mesPlacements[0].place.idPlace, "A1")
        self.assertFalse(neuf.mesPlaces[0].estLibre)
        self.assertEqual(neuf.nbPlacesLibres, 29)
        self.assertEqual(gareeRechargee.nbPassages, 1)

    def test_les_services_reviennent(self):
        """Maintenance, livraison et entretien reviennent avec leur type, leurs dates et leur rapport."""
        offre = Abonnement("Jour", 20.0)
        self.parking.addAbonnement(offre)
        awa = Client(1, "Awa Diallo", "3 rue Matabiau")
        awa.sAbonner(offre)
        voiture = awa.nouvelleVoiture("AB-123-CD", 1.45, 4.05)

        awa.demanderMaintenance()
        maintenance = awa.mesServices[-1]
        maintenance.immatriculation = "AB-123-CD"
        maintenance.effectuerMaintenance(voiture)
        awa.demanderLivraison(date.today(), 9, "12 rue des Lilas")
        livraison = awa.mesServices[-1]
        livraison.voiturier = Voiturier(2)
        livraison.effectuerLivraison()
        awa.demanderEntretien()
        self.depot.enregistrer(self.parking, [awa])

        Parking.reset()
        neuf = Parking()
        recharges = []
        self.depot.charger(neuf, recharges)

        services = recharges[0].mesServices
        self.assertEqual([type(s).__name__ for s in services], ["Maintenance", "Livraison", "Entretien"])
        maintenanceRechargee, livraisonRechargee, entretienRecharge = services
        self.assertEqual((maintenanceRechargee.rapport, maintenanceRechargee.dateService),
                         (maintenance.rapport, maintenance.dateService))
        self.assertEqual((livraisonRechargee.dateLiv, livraisonRechargee.heure, livraisonRechargee.adresseLiv),
                         (livraison.dateLiv, 9, "12 rue des Lilas"))
        self.assertEqual(livraisonRechargee.voiturier.numVoiturier, 2)
        self.assertEqual(livraisonRechargee.rapport, livraison.rapport)
        self.assertIsNone(entretienRecharge.dateService)
        self.assertIsNone(entretienRecharge.rapport)

    def test_charger_qui_echoue_ne_modifie_rien(self):
        """Avec un parking trop petit, charger lève une ValueError et laisse tout comme avant."""
        self.parking.addAbonnement(Abonnement("Jour", 20.0))
        teleporteur = Teleporteur()
        anciens = []
        for numero in (1, 2, 3):
            client = Client(numero, f"Client {numero}", "adresse")
            voiture = client.nouvelleVoiture(f"AA-{numero}", 1.5, 4.0)
            teleporteur.teleporterVoiture(voiture, self.parking.rechercherPlace(voiture))
            anciens.append(client)
        self.depot.enregistrer(self.parking, anciens)

        # un parking de deux places : la place A3 enregistrée n'y existe pas
        Parking.reset()
        petit = Parking(nbNiveaux=1, nbPlacesParNiveau=2)
        offre = Abonnement("Jour", 99.0)
        petit.addAbonnement(offre)
        present = Client(7, "Présent", "ici")
        voiture = present.nouvelleVoiture("PR-7", 1.5, 4.0)
        teleporteur.teleporterVoiture(voiture, petit.mesPlaces[1])
        clients = [present]
        etatAvant = [(place.estLibre, list(place.mesPlacements)) for place in petit.mesPlaces]

        with self.assertRaises(ValueError):
            self.depot.charger(petit, clients)

        self.assertEqual(clients, [present])
        self.assertEqual([(place.estLibre, place.mesPlacements) for place in petit.mesPlaces], etatAvant)
        self.assertEqual(petit.mesAbonnements, [offre])
        self.assertEqual(offre.mesContrats, [])

    def test_enregistrer_qui_echoue_garde_l_ancien_contenu(self):
        """Deux clients avec le même idClient : l'erreur est relevée et la base ne change pas."""
        self.depot.enregistrer(self.parking, [Client(1, "Awa Diallo", "3 rue Matabiau")])

        with self.assertRaises(sqlite3.IntegrityError):
            self.depot.enregistrer(self.parking, [Client(2, "Bob", "a"), Client(2, "Carole", "b")])

        recharges = []
        self.depot.charger(self.parking, recharges)
        self.assertEqual([(c.idClient, c.nom) for c in recharges], [(1, "Awa Diallo")])

if __name__ == "__main__":
    unittest.main()