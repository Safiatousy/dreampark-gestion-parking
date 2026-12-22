"""Tests de la classe Acces.

Auteurs : Safiatou Sy
"""

import unittest

# Ici on utilise surtout les vraies classes : Acces assemble tout le modèle, on veut vérifier
# que les vrais morceaux fonctionnent ensemble. Les faux objets ci-dessous servent à quelques tests.
from model.abonnement import Abonnement
from model.acces import Acces
from model.borne_ticket import BorneTicket
from model.camera import Camera
from model.client import Client
from model.panneau_affichage import PanneauAffichage
from model.parking import Parking
from model.place import Place
from model.placement import Placement
from model.teleporteur import Teleporteur
from model.voiture import Voiture


# Ce faux téléporteur note les voitures reçues pour tester
# Acces seul. Le vrai téléporteur de sortie est testé dans test_integration_reprendre_voiture.py.
class FauxTeleporteurSortie:

    def __init__(self):
        self.voituresRecues = []              # les voitures que l'accès a envoyées au téléporteur

    def teleporterVoitureSortie(self, voiture):
        self.voituresRecues.append(voiture)   # on note la voiture reçue
        return "Voiture rendue"               # réponse bidon, juste pour vérifier qu'elle est renvoyée


# Fausse caméra : elle note chaque capture demandée dans la liste « appels »
class FauxCamera(Camera):

    def __init__(self, appels):
        self.appels = appels

    def capturerHauteur(self, v):
        self.appels.append(("hauteur", v))
        return super().capturerHauteur(v)

    def capturerLongueur(self, v):
        self.appels.append(("longueur", v))
        return super().capturerLongueur(v)

    def capturerImmatr(self, v):
        self.appels.append(("immatriculation", v))
        return super().capturerImmatr(v)


# Fausse borne : elle note la lecture de la carte et répond le statut qu'on lui a donné
class FauxBorne(BorneTicket):

    def __init__(self, appels, statut):
        self.appels = appels
        self.statut = statut

    def recupererInfosCarte(self, c):
        self.appels.append(("carte", c))
        return self.statut


class TestAcces(unittest.TestCase):

    def setUp(self):
        Parking.reset()                       # Parking est un singleton : on repart d'un parking neuf
        self.parking = Parking(nbNiveaux=0)   # sans place au départ, chaque test ajoute les siennes
        self.acces = Acces(self.parking)

    def tearDown(self):
        Parking.reset()

    # cas normal : l'accès garde son parking et possède tous ses équipements
    def test_creation_acces_possede_ses_equipements(self):
        self.assertIs(self.acces.monParking, self.parking)
        self.assertIsInstance(self.acces.maCamera, Camera)
        self.assertIsInstance(self.acces.maBorne, BorneTicket)
        self.assertIsInstance(self.acces.monPanneau, PanneauAffichage)
        self.assertIsInstance(self.acces.telEntree, Teleporteur)
        self.assertIsInstance(self.acces.telSortie, Teleporteur)

    # cas limite : les deux téléporteurs sont deux objets, pas le même nommé deux fois
    def test_les_deux_teleporteurs_sont_distincts(self):
        self.assertIsNot(self.acces.telEntree, self.acces.telSortie)

    # cas normal : sans paramètre, l'accès prend le parking unique
    def test_parking_par_defaut_est_le_singleton(self):
        self.assertIs(Acces().monParking, self.parking)

    # cas normal : deux accès partagent le même parking mais ont chacun leurs équipements
    def test_deux_acces_partagent_le_parking_mais_pas_les_equipements(self):
        autre = Acces(self.parking)
        self.assertIs(autre.monParking, self.acces.monParking)
        self.assertIsNot(autre.maCamera, self.acces.maCamera)

    #actionnerCamera
    # cas normal : la caméra repère la voiture du client
    def test_actionner_camera_rend_la_voiture_du_client(self):
        client = Client(1, "Awa", "Toulouse")                          # un client...
        voiture = client.nouvelleVoiture("AB-123-CD", 1.5, 4.2)        # ...avec une voiture
        self.assertIs(self.acces.actionnerCamera(client), voiture)     # la caméra rend CETTE voiture

    # cas limite : une voiture déjà dans le parking est ignorée, on prend la suivante
    def test_actionner_camera_saute_la_voiture_deja_dans_le_parking(self):
        client = Client(1, "Awa", "Toulouse")
        dedans = client.nouvelleVoiture("AB-123-CD", 1.5, 4.2)
        dehors = client.nouvelleVoiture("EF-456-GH", 1.4, 4.0)
        dedans.estDansParking = True                                   # la première est déjà garée
        self.assertIs(self.acces.actionnerCamera(client), dehors)      # on rend la seconde

    # cas limite : toutes les voitures sont déjà dans le parking, il n'y a rien à faire entrer
    def test_actionner_camera_toutes_les_voitures_deja_dans_le_parking(self):
        client = Client(1, "Awa", "Toulouse")
        client.nouvelleVoiture("AB-123-CD", 1.5, 4.2).estDansParking = True
        self.assertIsNone(self.acces.actionnerCamera(client))          # aucune voiture ne peut entrer

    # cas limite : un client sans voiture
    def test_actionner_camera_client_sans_voiture(self):
        client = Client(1, "Awa", "Toulouse")
        self.assertIsNone(self.acces.actionnerCamera(client))          # rien à repérer

    # règle : la caméra repère seulement, elle ne gare pas la voiture
    def test_actionner_camera_ne_modifie_pas_la_voiture(self):
        client = Client(1, "Awa", "Toulouse")
        voiture = client.nouvelleVoiture("AB-123-CD", 1.5, 4.2)
        self.acces.actionnerCamera(client)
        self.assertFalse(voiture.estDansParking)                       # repérer n'est pas garer

    # --- actionnerPanneau ----------------------------------------------------
    # cas normal : le panneau affiche le nombre de places libres du vrai parking
    def test_actionner_panneau_affiche_le_nombre_de_places(self):
        for numero in (1, 2, 3):
            self.parking.ajouterPlace(Place(numero, "A", 5.0, 2.0))    # 3 places libres
        self.assertEqual(self.acces.actionnerPanneau(), "3 places disponibles")

    # cas limite : plus aucune place libre, le panneau affiche « Parking complet »
    def test_actionner_panneau_parking_complet(self):
        place = Place(1, "A", 5.0, 2.0)
        self.parking.ajouterPlace(place)
        place.addPlacementP(Placement(Voiture("XX-000-XX", 1.0, 3.0), place))  # la seule place est prise
        self.assertEqual(self.acces.actionnerPanneau(), "Parking complet")

    # règle : le panneau relit le parking à chaque appel, il suit les entrées de voitures
    def test_actionner_panneau_se_met_a_jour(self):
        place1 = Place(1, "A", 5.0, 2.0)
        place2 = Place(2, "A", 5.0, 2.0)
        self.parking.ajouterPlace(place1)
        self.parking.ajouterPlace(place2)
        self.assertEqual(self.acces.actionnerPanneau(), "2 places disponibles")   # avant
        place1.addPlacementP(Placement(Voiture("XX-000-XX", 1.0, 3.0), place1))   # une voiture se gare
        self.assertEqual(self.acces.actionnerPanneau(), "1 place disponible")     # après

    # --- lancerProcedureEntree : chemin B (aucune place) ---------------------
    MESSAGE_AUCUNE_PLACE = "Aucune place disponible pour votre véhicule"

    def client_avec_voiture(self):                                     # petit outil : un client et sa voiture
        client = Client(1, "Awa", "Toulouse")
        voiture = client.nouvelleVoiture("AB-123-CD", 1.5, 4.2)
        return client, voiture

    # chemin B, cas normal : le parking n'a aucune place
    def test_procedure_aucune_place(self):
        client, _ = self.client_avec_voiture()                         # parking vide de places
        self.assertEqual(self.acces.lancerProcedureEntree(client), self.MESSAGE_AUCUNE_PLACE)

    # chemin B, cas limite : il y a des places libres, mais aucune assez grande pour la voiture
    def test_procedure_places_libres_mais_aucune_compatible(self):
        self.parking.ajouterPlace(Place(1, "A", 3.0, 1.2))             # trop petite pour la voiture
        client, _ = self.client_avec_voiture()
        self.assertEqual(self.acces.lancerProcedureEntree(client), self.MESSAGE_AUCUNE_PLACE)

    # chemin B, cas limite : le parking est plein
    def test_procedure_parking_plein(self):
        place = Place(1, "A", 5.0, 2.0)
        self.parking.ajouterPlace(place)
        place.addPlacementP(Placement(Voiture("XX-000-XX", 1.0, 3.0), place))  # la seule place est prise
        client, _ = self.client_avec_voiture()
        self.assertEqual(self.acces.lancerProcedureEntree(client), self.MESSAGE_AUCUNE_PLACE)

    # chemin B, règle : quand il n'y a pas de place, pas de ticket et la voiture reste dehors
    def test_procedure_aucune_place_pas_de_ticket_ni_placement(self):
        client, voiture = self.client_avec_voiture()
        resultat = self.acces.lancerProcedureEntree(client)
        self.assertNotIn("Ticket", resultat)                           # pas de ticket délivré
        self.assertFalse(voiture.estDansParking)                       # la voiture n'est pas entrée
        self.assertEqual(voiture.mesPlacements, [])                    # aucun placement enregistré

    # cas limite : un client sans voiture, on ne lance pas la procédure
    def test_procedure_client_sans_voiture(self):
        client = Client(2, "Bob", "Albi")                              # pas de voiture
        self.assertEqual(self.acces.lancerProcedureEntree(client), "Aucune voiture à faire entrer")

    # cas normal : Client.entrerParking passe bien par Acces (test d'assemblage avec les vraies classes)
    def test_client_entrer_parking_lance_la_procedure(self):
        client, _ = self.client_avec_voiture()
        self.assertEqual(client.entrerParking(self.acces), self.MESSAGE_AUCUNE_PLACE)  # Client -> Acces

    # --- lancerProcedureEntree : chemin A (super-abonné) ---------------------
    def super_abonne_avec_voiture(self):                               # petit outil : un super-abonné et sa voiture
        client, voiture = self.client_avec_voiture()
        client.sAbonner(Abonnement("Pack Garantie", 150.0, estPackGar=True))  # le pack garantie = super-abonné
        return client, voiture

    # chemin A, cas normal : le super-abonné est envoyé directement au téléporteur
    def test_procedure_super_abonne_va_au_teleporteur(self):
        client, voiture = self.super_abonne_avec_voiture()
        resultat = self.acces.lancerProcedureEntree(client)
        self.assertEqual(resultat, self.acces.telEntree.teleporterVoitureSuperAbonne(voiture))  # le texte du téléporteur
        self.assertIn(voiture.immatriculation, resultat)               # il parle bien de cette voiture

    # chemin A, règle : sa place est réservée, donc il entre même si le parking n'a aucune place
    def test_procedure_super_abonne_pas_besoin_de_place_libre(self):
        client, voiture = self.super_abonne_avec_voiture()             # le parking n'a AUCUNE place
        resultat = self.acces.lancerProcedureEntree(client)
        self.assertEqual(resultat, "Voiture AB-123-CD dirigée vers sa place réservée")
        self.assertTrue(voiture.estDansParking)

    # cas limite : un abonné ordinaire n'est pas un super-abonné, il passe par la recherche de place
    def test_procedure_abonne_simple_n_est_pas_super_abonne(self):
        client, _ = self.client_avec_voiture()
        client.sAbonner(Abonnement("Jour", 20.0))                      # abonné, mais pas pack garantie
        self.assertEqual(self.acces.lancerProcedureEntree(client), self.MESSAGE_AUCUNE_PLACE)  # il cherche une place

    # chemin A, règle : l'entrée est notée dans la trace du super-abonné, sans placement ni place prise
    def test_procedure_super_abonne_note_le_passage(self):
        self.trois_places()
        client, voiture = self.super_abonne_avec_voiture()
        self.acces.lancerProcedureEntree(client)
        self.assertEqual(len(voiture.mesPassagesSuperAbonne), 1)
        self.assertEqual(voiture.mesPlacements, [])
        self.assertEqual(self.parking.nbPlacesLibres, 3)

    # chemin A, cas limite : parking plein, le super-abonné entre quand même, sans placement
    def test_procedure_super_abonne_parking_plein_sans_placement(self):
        place = Place(1, "A", 5.0, 2.0)
        self.parking.ajouterPlace(place)
        place.addPlacementP(Placement(Voiture("XX-000-XX", 1.0, 3.0), place))  # la seule place est prise
        client, voiture = self.super_abonne_avec_voiture()
        self.acces.lancerProcedureEntree(client)
        self.assertTrue(voiture.estDansParking)
        self.assertEqual(len(voiture.mesPassagesSuperAbonne), 1)
        self.assertEqual(voiture.mesPlacements, [])
        self.assertEqual(self.parking.nbPlacesLibres, 0)

    # chemin A, règle : la sortie d'un super-abonné marche comme avant et garde sa trace
    def test_sortie_super_abonne_garde_la_trace(self):
        self.trois_places()
        client, voiture = self.super_abonne_avec_voiture()
        self.acces.lancerProcedureEntree(client)
        self.assertEqual(self.acces.lancerProcedureSortie(client), "Voiture AB-123-CD rendue à son propriétaire")
        self.assertFalse(voiture.estDansParking)
        self.assertEqual(len(voiture.mesPassagesSuperAbonne), 1)
        self.assertEqual(self.parking.nbPlacesLibres, 3)

    # chemin A, cas limite : un super-abonné sans voiture, rien à faire entrer
    def test_procedure_super_abonne_sans_voiture(self):
        client = Client(3, "Chloé", "Blagnac")
        client.sAbonner(Abonnement("Pack Garantie", 150.0, estPackGar=True))
        self.assertEqual(self.acces.lancerProcedureEntree(client), "Aucune voiture à faire entrer")

    #lancerProcedureEntree : chemin C (place trouvée, client abonné)
    def abonne_avec_voiture(self):                                     # petit outil : un abonné simple et sa voiture
        client, voiture = self.client_avec_voiture()
        client.sAbonner(Abonnement("Jour", 20.0))                      # abonné, pas pack garantie
        return client, voiture

    # chemin C, cas normal l'abonné reçoit un ticket et sa place
    def test_procedure_abonne_ticket_et_place(self):
        place = Place(1, "A", 5.0, 2.0)
        self.parking.ajouterPlace(place)
        client, _ = self.abonne_avec_voiture()
        resultat = self.acces.lancerProcedureEntree(client)
        self.assertIn("Ticket", resultat)                              # un ticket est délivré
        self.assertIn(place.idPlace, resultat)                         # le client est informé de sa place ("A1")

    # chemin C, règle : les services sont proposés avant le ticket
    def test_procedure_abonne_services_proposes_avant_le_ticket(self):
        self.parking.ajouterPlace(Place(1, "A", 5.0, 2.0))
        client, _ = self.abonne_avec_voiture()
        resultat = self.acces.lancerProcedureEntree(client)
        services = self.acces.maBorne.proposerServices()
        self.assertIn(services, resultat)                              # les services sont proposés
        self.assertLess(resultat.index(services), resultat.index("Ticket"))  # ...avant le ticket

    # chemin C, règle : la voiture est vraiment garée (place occupée, placement relié à la place)
    def test_procedure_abonne_la_voiture_est_garee(self):
        place = Place(1, "A", 5.0, 2.0)
        self.parking.ajouterPlace(place)
        client, voiture = self.abonne_avec_voiture()
        self.acces.lancerProcedureEntree(client)
        self.assertFalse(place.estLibre)                               # la place est occupée
        self.assertTrue(voiture.estDansParking)                        # la voiture est dans le parking
        self.assertIs(voiture.placementEnCours().place, place)         # et son placement pointe vers cette place

    # chemin C, règle : le nombre de places libres baisse de un
    def test_procedure_abonne_une_place_de_moins(self):
        self.parking.ajouterPlace(Place(1, "A", 5.0, 2.0))
        self.parking.ajouterPlace(Place(2, "A", 5.0, 2.0))
        client, _ = self.abonne_avec_voiture()
        self.acces.lancerProcedureEntree(client)
        self.assertEqual(self.parking.nbPlacesLibres, 1)               # 2 places avant, 1 après

    # chemin C, règle : l'abonné ne se voit pas proposer le paiement (c'est le rôle du chemin D)
    def test_procedure_abonne_pas_de_proposition_de_paiement(self):
        self.parking.ajouterPlace(Place(1, "A", 5.0, 2.0))
        client, _ = self.abonne_avec_voiture()
        resultat = self.acces.lancerProcedureEntree(client)
        self.assertNotIn(self.acces.maBorne.proposerTypePaiement(), resultat)  # c'est le chemin D qui le propose

    # chemin C puis B, cas limite : abonné, mais aucune place assez grande, il n'entre pas
    def test_procedure_abonne_aucune_place_compatible(self):
        self.parking.ajouterPlace(Place(1, "A", 3.0, 1.2))             # trop petite
        client, voiture = self.abonne_avec_voiture()
        self.assertEqual(self.acces.lancerProcedureEntree(client), self.MESSAGE_AUCUNE_PLACE)
        self.assertFalse(voiture.estDansParking)                       # la voiture n'est pas entrée

    # --- lancerProcedureEntree : chemin D (place trouvée, client non abonné) -
    def preparer_parking_avec_une_offre(self):                         # un parking avec une place et une offre
        self.parking.ajouterPlace(Place(1, "A", 5.0, 2.0))
        self.parking.addAbonnement(Abonnement("Jour", 20.0))           # l'offre que la borne va proposer

    # chemin D, cas normal : le client non abonné reçoit un ticket avec sa place
    def test_procedure_non_abonne_ticket_et_place(self):
        self.preparer_parking_avec_une_offre()
        client, _ = self.client_avec_voiture()                         # client classique : aucun abonnement
        resultat = self.acces.lancerProcedureEntree(client)
        self.assertIn("Ticket", resultat)                              # un ticket est délivré
        self.assertIn("A1", resultat)                                  # avec sa place

    # chemin D, règle : d'abord le paiement, puis les offres, puis le ticket
    def test_procedure_non_abonne_paiement_et_abonnements_avant_le_ticket(self):
        self.preparer_parking_avec_une_offre()
        client, _ = self.client_avec_voiture()
        resultat = self.acces.lancerProcedureEntree(client)
        paiement = self.acces.maBorne.proposerTypePaiement()
        self.assertIn(paiement, resultat)                              # le mode de paiement est demandé
        self.assertIn("Jour", resultat)                                # l'offre du parking est proposée
        self.assertLess(resultat.index(paiement), resultat.index("Jour"))   # d'abord le paiement...
        self.assertLess(resultat.index("Jour"), resultat.index("Ticket"))   # ...puis les offres, puis le ticket

    # chemin D, règle : la voiture est garée sur la place compatible (A1)
    def test_procedure_non_abonne_la_voiture_est_garee(self):
        self.preparer_parking_avec_une_offre()
        client, voiture = self.client_avec_voiture()
        self.acces.lancerProcedureEntree(client)
        self.assertTrue(voiture.estDansParking)                        # la voiture est dans le parking
        self.assertEqual(voiture.placementEnCours().place.idPlace, "A1")  # sur la place A1

    # chemin D, règle : le nombre de places libres baisse de un
    def test_procedure_non_abonne_une_place_de_moins(self):
        self.preparer_parking_avec_une_offre()
        client, _ = self.client_avec_voiture()
        self.acces.lancerProcedureEntree(client)
        self.assertEqual(self.parking.nbPlacesLibres, 0)               #la seule place est prise

    # lancerProcedureSortie
    MESSAGE_AUCUNE_VOITURE = "Aucune voiture à récupérer"

    def acces_avec_faux_teleporteur(self):                             #petit outil remplace le téléporteur de sortie
        faux = FauxTeleporteurSortie()
        self.acces.telSortie = faux
        return faux

    # cas limite : un client sans voiture, le téléporteur n'est pas activé
    def test_sortie_client_sans_voiture(self):
        faux = self.acces_avec_faux_teleporteur()
        client = Client(1, "Awa", "Toulouse")
        self.assertEqual(self.acces.lancerProcedureSortie(client), self.MESSAGE_AUCUNE_VOITURE)
        self.assertEqual(faux.voituresRecues, [])                      # le téléporteur n'a rien reçu

    # cas limite : sa voiture n'est pas dans le parking, il n'y a rien à rendre
    def test_sortie_voiture_pas_dans_le_parking(self):
        faux = self.acces_avec_faux_teleporteur()
        client, _ = self.client_avec_voiture()                         # voiture neuve : dehors
        self.assertEqual(self.acces.lancerProcedureSortie(client), self.MESSAGE_AUCUNE_VOITURE)
        self.assertEqual(faux.voituresRecues, [])

    # cas normal : la voiture garée est envoyée au téléporteur, et on renvoie sa réponse
    def test_sortie_voiture_garee_envoyee_au_teleporteur(self):
        faux = self.acces_avec_faux_teleporteur()
        client, voiture = self.client_avec_voiture()
        voiture.estDansParking = True                                  # elle est garée
        self.assertEqual(self.acces.lancerProcedureSortie(client), "Voiture rendue")
        self.assertEqual(faux.voituresRecues, [voiture])               # et c'est bien CETTE voiture

    # cas limite : le client a une voiture dehors et une garée, on rend la garée
    def test_sortie_seule_la_voiture_garee_est_rendue(self):
        faux = self.acces_avec_faux_teleporteur()
        client, _ = self.client_avec_voiture()                         # celle-ci reste dehors
        garee = client.nouvelleVoiture("EF-456-GH", 1.4, 4.0)
        garee.estDansParking = True
        self.acces.lancerProcedureSortie(client)
        self.assertEqual(faux.voituresRecues, [garee])

    # cas limite : deux voitures garées, on rend la première de la liste
    def test_sortie_deux_voitures_garees_on_rend_la_premiere(self):
        faux = self.acces_avec_faux_teleporteur()
        client, premiere = self.client_avec_voiture()
        seconde = client.nouvelleVoiture("EF-456-GH", 1.4, 4.0)
        premiere.estDansParking = True
        seconde.estDansParking = True
        self.acces.lancerProcedureSortie(client)
        self.assertEqual(faux.voituresRecues, [premiere])

    # --- caméra et carte pendant l'entrée --------------------------------------
    # règle du diagramme d'activité : d'abord les informations de la voiture, puis la carte
    def test_entree_camera_puis_carte(self):
        appels = []
        self.acces.maCamera = FauxCamera(appels)
        self.acces.maBorne = FauxBorne(appels, "classique")
        client, voiture = self.client_avec_voiture()
        self.acces.lancerProcedureEntree(client)
        self.assertEqual(appels, [("hauteur", voiture), ("longueur", voiture),
                                  ("immatriculation", voiture), ("carte", client)])

    # cas limite : sans voiture à faire entrer, rien n'est capturé et la carte n'est pas lue
    def test_entree_sans_voiture_ni_capture_ni_carte(self):
        appels = []
        self.acces.maCamera = FauxCamera(appels)
        self.acces.maBorne = FauxBorne(appels, "classique")
        self.acces.lancerProcedureEntree(Client(2, "Bob", "Albi"))
        self.assertEqual(appels, [])

    # règle : le chemin suit le statut donné par la borne (ici « super-abonné » pour un client sans abonnement)
    def test_entree_suit_le_statut_lu_par_la_borne(self):
        self.acces.maBorne = FauxBorne([], "super-abonné")
        client, voiture = self.client_avec_voiture()
        resultat = self.acces.lancerProcedureEntree(client)            # parking sans aucune place
        self.assertEqual(resultat, self.acces.telEntree.teleporterVoitureSuperAbonne(voiture))

    # règle : la place est cherchée avec la longueur relevée par la caméra, pas celle de la voiture
    def test_place_cherchee_avec_la_longueur_relevee(self):
        self.parking.ajouterPlace(Place(1, "A", 5.0, 2.0))
        self.acces.maCamera = FauxCamera([])
        self.acces.maCamera.capturerLongueur = lambda v: 6.0           # la caméra voit une voiture trop longue
        client, voiture = self.client_avec_voiture()                   # en réalité : 4,2 m
        self.assertEqual(self.acces.lancerProcedureEntree(client), self.MESSAGE_AUCUNE_PLACE)
        self.assertFalse(voiture.estDansParking)

    # règle : même chose pour la hauteur relevée
    def test_place_cherchee_avec_la_hauteur_relevee(self):
        self.parking.ajouterPlace(Place(1, "A", 5.0, 2.0))
        self.acces.maCamera = FauxCamera([])
        self.acces.maCamera.capturerHauteur = lambda v: 2.2            # la caméra voit une voiture trop haute
        client, _ = self.client_avec_voiture()                         # en réalité : 1,5 m
        self.assertEqual(self.acces.lancerProcedureEntree(client), self.MESSAGE_AUCUNE_PLACE)

    # --- le panneau est actionné par l'accès -----------------------------------
    def trois_places(self):                                            # petit outil
        for numero in (1, 2, 3):
            self.parking.ajouterPlace(Place(numero, "A", 5.0, 2.0))

    # cas normal : après une entrée, le panneau affiche une place de moins
    def test_panneau_apres_une_entree(self):
        self.trois_places()
        client, _ = self.client_avec_voiture()
        self.acces.lancerProcedureEntree(client)
        self.assertEqual(self.acces.monPanneau.texte, "2 places disponibles")

    # cas particulier : après l'entrée d'un super-abonné, le panneau est aussi rafraîchi
    def test_panneau_apres_entree_super_abonne(self):
        self.trois_places()
        client, _ = self.super_abonne_avec_voiture()
        self.acces.lancerProcedureEntree(client)
        self.assertEqual(self.acces.monPanneau.texte, "3 places disponibles")

    # cas normal : après la sortie, la place libérée est comptée
    def test_panneau_apres_une_sortie(self):
        self.trois_places()
        client, _ = self.client_avec_voiture()
        self.acces.lancerProcedureEntree(client)
        self.acces.lancerProcedureSortie(client)
        self.assertEqual(self.acces.monPanneau.texte, "3 places disponibles")

    # cas limite : une sortie refusée ne touche pas au panneau
    def test_panneau_inchange_si_sortie_refusee(self):
        client, _ = self.client_avec_voiture()
        self.acces.lancerProcedureSortie(client)
        self.assertIsNone(self.acces.monPanneau.texte)

    # règle : une entrée puis une sortie rafraîchissent aussi le panneau de l'autre accès
    def test_les_deux_panneaux_sont_rafraichis(self):
        self.trois_places()
        sortie = Acces(self.parking)                                   # le second accès du même parking
        client, _ = self.client_avec_voiture()
        self.acces.lancerProcedureEntree(client)                       # entrée par le premier accès
        self.assertEqual(sortie.monPanneau.texte, "2 places disponibles")
        sortie.lancerProcedureSortie(client)                           # sortie par le second
        self.assertEqual(self.acces.monPanneau.texte, "3 places disponibles")
        self.assertEqual(sortie.monPanneau.texte, "3 places disponibles")

    # --- regarerVoiture (fin d'une maintenance ou d'un entretien) --------------
    # cas normal : la voiture avait une place, elle est garée sur la première place compatible
    def test_regarer_voiture_qui_avait_une_place(self):
        self.trois_places()
        _, voiture = self.client_avec_voiture()
        self.acces.regarerVoiture(voiture, True)
        self.assertTrue(voiture.estDansParking)
        self.assertEqual(voiture.placementEnCours().place.idPlace, "A1")
        self.assertEqual(self.acces.monPanneau.texte, "2 places disponibles")

    # règle : le placement du retour est marqué comme retour de service
    def test_regarer_voiture_marque_le_retour_de_service(self):
        self.trois_places()
        _, voiture = self.client_avec_voiture()
        self.acces.regarerVoiture(voiture, True)
        self.assertTrue(voiture.placementEnCours().retourService)

    # cas particulier : sans place avant la sortie (super-abonné), retour sans placement
    def test_regarer_voiture_sans_place(self):
        self.trois_places()
        _, voiture = self.client_avec_voiture()
        self.acces.regarerVoiture(voiture, False)
        self.assertTrue(voiture.estDansParking)
        self.assertEqual(voiture.mesPlacements, [])
        self.assertEqual(self.acces.monPanneau.texte, "3 places disponibles")

    # règle : le retour d'une voiture sans place après un service n'est pas un nouveau passage
    def test_regarer_voiture_sans_place_ne_note_pas_de_passage(self):
        self.trois_places()
        _, voiture = self.client_avec_voiture()
        self.acces.regarerVoiture(voiture, False)
        self.assertEqual(voiture.mesPassagesSuperAbonne, [])

    # --- sortie avec immatriculation -----------------------------------------
    def client_avec_deux_voitures_garees(self):                        # petit outil
        client, premiere = self.client_avec_voiture()
        seconde = client.nouvelleVoiture("EF-456-GH", 1.4, 4.0)
        premiere.estDansParking = True
        seconde.estDansParking = True
        return client, premiere, seconde

    # cas normal : immatriculation valide, la voiture demandée est rendue
    def test_sortie_immatriculation_valide(self):
        faux = self.acces_avec_faux_teleporteur()
        client, voiture = self.client_avec_voiture()
        voiture.estDansParking = True
        self.assertEqual(self.acces.lancerProcedureSortie(client, "AB-123-CD"), "Voiture rendue")
        self.assertEqual(faux.voituresRecues, [voiture])

    # cas normal : avec deux voitures garées, l'immatriculation choisit la seconde
    def test_sortie_deux_voitures_avec_choix(self):
        faux = self.acces_avec_faux_teleporteur()
        client, _, seconde = self.client_avec_deux_voitures_garees()
        self.acces.lancerProcedureSortie(client, "EF-456-GH")
        self.assertEqual(faux.voituresRecues, [seconde])

    # cas limite : deux voitures de même plaque, la première garée de la liste est rendue
    def test_sortie_deux_voitures_meme_plaque_rend_la_premiere(self):
        faux = self.acces_avec_faux_teleporteur()
        client, premiere = self.client_avec_voiture()                  # AB-123-CD
        seconde = client.nouvelleVoiture("AB-123-CD", 1.4, 4.0)
        premiere.estDansParking = True
        seconde.estDansParking = True
        self.acces.lancerProcedureSortie(client, "AB-123-CD")
        self.assertEqual(faux.voituresRecues, [premiere])

    # cas d'erreur : immatriculation inconnue, le téléporteur n'est pas activé
    def test_sortie_ticket_invalide(self):
        faux = self.acces_avec_faux_teleporteur()
        client, _, _ = self.client_avec_deux_voitures_garees()
        self.assertEqual(self.acces.lancerProcedureSortie(client, "ZZ-999-ZZ"), "Ticket invalide")
        self.assertEqual(faux.voituresRecues, [])

    # cas d'erreur : la voiture demandée est au client, mais elle est dehors
    def test_sortie_voiture_demandee_dehors(self):
        faux = self.acces_avec_faux_teleporteur()
        client, voiture = self.client_avec_voiture()                   # AB-123-CD reste dehors
        client.nouvelleVoiture("EF-456-GH", 1.4, 4.0).estDansParking = True
        self.assertEqual(self.acces.lancerProcedureSortie(client, voiture.immatriculation), "Ticket invalide")
        self.assertEqual(faux.voituresRecues, [])

    # cas d'erreur : on ne peut pas récupérer la voiture d'un autre client
    def test_sortie_voiture_d_un_autre_client(self):
        faux = self.acces_avec_faux_teleporteur()
        client, voiture = self.client_avec_voiture()
        voiture.estDansParking = True
        autre = Client(2, "Bob", "Albi")
        autre.nouvelleVoiture("EF-456-GH", 1.4, 4.0).estDansParking = True
        self.assertEqual(self.acces.lancerProcedureSortie(client, "EF-456-GH"), "Ticket invalide")
        self.assertEqual(faux.voituresRecues, [])

    # cas limite : aucune voiture garée, même avec une immatriculation
    def test_sortie_aucune_voiture_garee_avec_immatriculation(self):
        faux = self.acces_avec_faux_teleporteur()
        client, voiture = self.client_avec_voiture()
        resultat = self.acces.lancerProcedureSortie(client, voiture.immatriculation)
        self.assertEqual(resultat, self.MESSAGE_AUCUNE_VOITURE)
        self.assertEqual(faux.voituresRecues, [])


if __name__ == "__main__":
    unittest.main()