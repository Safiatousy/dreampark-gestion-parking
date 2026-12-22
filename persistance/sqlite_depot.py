"""Dépôt SQLite : enregistre et recharge l'état du parking.

Auteur : Salim Hadji Houssam
"""

import sqlite3
from datetime import date, datetime
from model.client import Client
from model.abonnement import Abonnement
from model.contrat import Contrat
from model.placement import Placement
from model.service import Maintenance, Entretien, Livraison
from model.voiturier import Voiturier


class SqliteDepot:
    """Enregistre les clients et leurs voitures dans une base SQLite, et les recharge."""

    def __init__(self, chemin="parking.db"):
        """Ouvre la base au chemin donné et crée les tables si besoin."""
        # ":memory:" donne une base en mémoire : les tests n'écrivent aucun fichier
        self.connexion = sqlite3.connect(chemin)
        self._creerTables()

    def _creerTables(self):
        """Crée les tables si elles n'existent pas encore."""
        curseur = self.connexion.cursor()
        curseur.execute("""
            CREATE TABLE IF NOT EXISTS client (
                idClient INTEGER PRIMARY KEY,
                nom TEXT NOT NULL,
                adresse TEXT NOT NULL
            )""")
        curseur.execute("""
            CREATE TABLE IF NOT EXISTS voiture (
                idVoiture INTEGER PRIMARY KEY AUTOINCREMENT,
                immatriculation TEXT NOT NULL,
                hauteur REAL NOT NULL,
                longueur REAL NOT NULL,
                estDansParking INTEGER NOT NULL,
                idClient INTEGER NOT NULL REFERENCES client(idClient)
            )""")

        curseur.execute("""
            CREATE TABLE IF NOT EXISTS abonnement (
                libelle TEXT PRIMARY KEY,
                prix REAL NOT NULL,
                estPackGar INTEGER NOT NULL
            )""")
        curseur.execute("""
            CREATE TABLE IF NOT EXISTS contrat (
                idClient INTEGER PRIMARY KEY REFERENCES client(idClient),
                libelleOffre TEXT NOT NULL REFERENCES abonnement(libelle),
                dateDebut TEXT NOT NULL,
                dateFin TEXT
            )""")
        curseur.execute("""
            CREATE TABLE IF NOT EXISTS passage_super_abonne (
                idPassage INTEGER PRIMARY KEY AUTOINCREMENT,
                idVoiture INTEGER NOT NULL REFERENCES voiture(idVoiture),
                dateEntree TEXT NOT NULL
            )""")
        # les places ne sont pas enregistrées : le Parking les recrée, on les retrouve par (niveau, numero)
        curseur.execute("""
            CREATE TABLE IF NOT EXISTS placement (
                idPlacement INTEGER PRIMARY KEY AUTOINCREMENT,
                idVoiture INTEGER NOT NULL REFERENCES voiture(idVoiture),
                niveau TEXT NOT NULL,
                numero INTEGER NOT NULL,
                dateDebut TEXT NOT NULL,
                dateFin TEXT,
                retourService INTEGER NOT NULL
            )""")
        # genre dit quel service recréer ; les 4 dernières colonnes ne servent qu'à la livraison
        curseur.execute("""
            CREATE TABLE IF NOT EXISTS service (
                idService INTEGER PRIMARY KEY AUTOINCREMENT,
                idClient INTEGER NOT NULL REFERENCES client(idClient),
                genre TEXT NOT NULL,
                dateDemande TEXT NOT NULL,
                dateService TEXT,
                rapport TEXT,
                immatriculation TEXT,
                dateLiv TEXT,
                heure INTEGER,
                adresseLiv TEXT,
                numVoiturier INTEGER
            )""")
        
        self.connexion.commit()


    def enregistrer(self, parking, clients):
        """Enregistre les offres, les clients, leurs voitures et leurs contrats. La base reprend l'état du programme."""
        curseur = self.connexion.cursor()
        # si une écriture échoue, on annule tout : la base garde son ancien état
        try:
            # on vide d'abord les tables qui dépendent des autres, puis on réécrit tout
            curseur.execute("DELETE FROM service")
            curseur.execute("DELETE FROM contrat")
            curseur.execute("DELETE FROM placement")
            curseur.execute("DELETE FROM passage_super_abonne")
            curseur.execute("DELETE FROM voiture")
            curseur.execute("DELETE FROM client")
            curseur.execute("DELETE FROM abonnement")
            for offre in parking.mesAbonnements:
                curseur.execute(
                    "INSERT INTO abonnement (libelle, prix, estPackGar) VALUES (?, ?, ?)",
                    (offre.libelle, offre.prix, int(offre.estPackGar)))
            for client in clients:
                curseur.execute(
                    "INSERT INTO client (idClient, nom, adresse) VALUES (?, ?, ?)",
                    (client.idClient, client.nom, client.adresse))
                for voiture in client.mesVoitures:
                    curseur.execute(
                        "INSERT INTO voiture (immatriculation, hauteur, longueur, estDansParking, idClient) "
                        "VALUES (?, ?, ?, ?, ?)",
                        (voiture.immatriculation, voiture.hauteur, voiture.longueur,
                         int(voiture.estDansParking), client.idClient))
                    # lastrowid : le numéro que la base vient de donner à cette voiture
                    idVoiture = curseur.lastrowid
                    for dateEntree in voiture.mesPassagesSuperAbonne:
                        curseur.execute(
                            "INSERT INTO passage_super_abonne (idVoiture, dateEntree) VALUES (?, ?)",
                            (idVoiture, dateEntree.isoformat()))
                    for placement in voiture.mesPlacements:
                        # dateFin vaut None tant que la voiture est garée
                        finPlacement = placement.dateFin.isoformat() if placement.dateFin is not None else None
                        curseur.execute(
                            "INSERT INTO placement (idVoiture, niveau, numero, dateDebut, dateFin, retourService) "
                            "VALUES (?, ?, ?, ?, ?, ?)",
                            (idVoiture, placement.place.niveau, placement.place.numero,
                             placement.dateDebut.isoformat(), finPlacement, int(placement.retourService)))
                contrat = client.monContrat
                if contrat is not None:
                    # dateFin vaut None tant que le contrat est en cours : None devient NULL dans la base
                    fin = contrat.dateFin.isoformat() if contrat.dateFin is not None else None
                    curseur.execute(
                        "INSERT INTO contrat (idClient, libelleOffre, dateDebut, dateFin) VALUES (?, ?, ?, ?)",
                        (client.idClient, client.monAbonnement.libelle, contrat.dateDebut.isoformat(), fin))
                for service in client.mesServices:
                    # None tant que le service n'est pas effectué
                    faitLe = service.dateService.isoformat() if service.dateService is not None else None
                    dateLiv, heure, adresseLiv, numVoiturier = None, None, None, None
                    if isinstance(service, Livraison):
                        dateLiv = service.dateLiv.isoformat()
                        heure = service.heure
                        adresseLiv = service.adresseLiv
                        if service.voiturier is not None:
                            numVoiturier = service.voiturier.numVoiturier
                    curseur.execute(
                        "INSERT INTO service (idClient, genre, dateDemande, dateService, rapport, "
                        "immatriculation, dateLiv, heure, adresseLiv, numVoiturier) "
                        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                        (client.idClient, type(service).__name__, service.dateDemande.isoformat(), faitLe,
                         service.rapport, service.immatriculation, dateLiv, heure, adresseLiv, numVoiturier))
            self.connexion.commit()
        except Exception:
            self.connexion.rollback()
            raise

    def charger(self, parking, clients):
        """Remplace la liste clients par celle de la base, et remet les offres dans le parking.

        Tout ou rien : si une erreur arrive pendant la lecture, ni la liste ni le parking ne changent.
        """
        # première partie : on lit tout dans des variables locales, sans rien modifier
        nouveauxClients = []
        nouveauxPlacements = []   # à ranger dans les places à la fin
        nouveauxContrats = []     # couples (offre, contrat) à ranger dans les offres à la fin
        places = {(place.niveau, place.numero): place for place in parking.mesPlaces}
        curseur = self.connexion.cursor()
        # les offres d'abord : les contrats des clients ont besoin de les retrouver
        offres = {offre.libelle: offre for offre in parking.mesAbonnements}
        nouvellesOffres = []
        for libelle, prix, estPackGar in curseur.execute(
                "SELECT libelle, prix, estPackGar FROM abonnement").fetchall():
            offre = Abonnement(libelle, prix, bool(estPackGar))
            nouvellesOffres.append(offre)
            offres[libelle] = offre   # l'offre de la base passe avant celle de même libellé

        for idClient, nom, adresse in curseur.execute(
                "SELECT idClient, nom, adresse FROM client ORDER BY idClient").fetchall():
            client = Client(idClient, nom, adresse)
            for idVoiture, immatriculation, hauteur, longueur, dedans in curseur.execute(
                    "SELECT idVoiture, immatriculation, hauteur, longueur, estDansParking "
                    "FROM voiture WHERE idClient = ? ORDER BY idVoiture", (idClient,)).fetchall():
                voiture = client.nouvelleVoiture(immatriculation, hauteur, longueur)
                voiture.estDansParking = bool(dedans)
                for (dateEntree,) in curseur.execute(
                        "SELECT dateEntree FROM passage_super_abonne "
                        "WHERE idVoiture = ? ORDER BY idPassage", (idVoiture,)).fetchall():
                    voiture.addPassageSuperAbonne(datetime.fromisoformat(dateEntree))
                for niveau, numero, debutPlacement, finPlacement, retour in curseur.execute(
                        "SELECT niveau, numero, dateDebut, dateFin, retourService "
                        "FROM placement WHERE idVoiture = ? ORDER BY idPlacement", (idVoiture,)).fetchall():
                    place = places.get((niveau, numero))
                    if place is None:
                        raise ValueError(
                            f"La place {niveau}{numero} enregistrée dans la base n'existe pas dans le parking.")
                    placement = Placement(voiture, place, datetime.fromisoformat(debutPlacement))
                    if finPlacement is not None:
                        placement.dateFin = datetime.fromisoformat(finPlacement)
                    placement.retourService = bool(retour)
                    # liens remis à la main : addPlacementV changerait les dates et estDansParking
                    voiture.mesPlacements.append(placement)
                    nouveauxPlacements.append(placement)
            ligne = curseur.execute(
                "SELECT libelleOffre, dateDebut, dateFin FROM contrat WHERE idClient = ?",
                (idClient,)).fetchone()
            if ligne is not None:
                libelle, debut, fin = ligne
                contrat = Contrat(datetime.fromisoformat(debut),
                                  datetime.fromisoformat(fin) if fin is not None else None)
                offre = offres[libelle]
                nouveauxContrats.append((offre, contrat))
                # on remet les liens à la main : sAbonner créerait un NOUVEAU contrat daté d'aujourd'hui
                client.monAbonnement = offre
                client.monContrat = contrat
            for (genre, demande, faitLe, rapport, immatriculation,
                 dateLiv, heure, adresseLiv, numVoiturier) in curseur.execute(
                    "SELECT genre, dateDemande, dateService, rapport, immatriculation, "
                    "dateLiv, heure, adresseLiv, numVoiturier "
                    "FROM service WHERE idClient = ? ORDER BY idService", (idClient,)).fetchall():
                dateDemande = date.fromisoformat(demande)
                if genre == "Maintenance":
                    service = Maintenance(dateDemande)
                elif genre == "Entretien":
                    service = Entretien(dateDemande)
                elif genre == "Livraison":
                    voiturier = Voiturier(numVoiturier) if numVoiturier is not None else None
                    service = Livraison(dateDemande, date.fromisoformat(dateLiv),
                                        heure, adresseLiv, voiturier)
                else:
                    raise ValueError(f"Genre de service inconnu dans la base : {genre}")
                service.dateService = date.fromisoformat(faitLe) if faitLe is not None else None
                service.rapport = rapport
                service.immatriculation = immatriculation
                client.mesServices.append(service)
            nouveauxClients.append(client)

        # seconde partie : tout a été lu sans erreur, on peut remplacer le contenu
        clients.clear()
        clients.extend(nouveauxClients)
        # on remet les places à zéro, puis les placements relus les occupent de nouveau
        for place in parking.mesPlaces:
            place.estLibre = True
            place.mesPlacements.clear()
        for placement in nouveauxPlacements:
            placement.place.mesPlacements.append(placement)
            if placement.estEnCours:
                placement.place.estLibre = False
        # addAbonnement remplace l'offre de même libellé, il n'y a donc pas de doublon
        for offre in nouvellesOffres:
            parking.addAbonnement(offre)
        for offre, contrat in nouveauxContrats:
            offre.addContrat(contrat)

    def fermer(self):
        """Ferme la connexion à la base."""
        self.connexion.close()
