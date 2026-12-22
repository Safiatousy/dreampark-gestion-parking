"""Classe Acces : les procédures d'entrée et de sortie.

Auteurs : Safiatou Sy
"""

from model.parking import Parking                      # l'accès connaît le parking
from model.camera import Camera                        # il possède une caméra
from model.borne_ticket import BorneTicket             # une borne
from model.teleporteur import Teleporteur              # deux téléporteurs
from model.panneau_affichage import PanneauAffichage   # un panneau
from model.voiture import Voiture                      # pour noter ce que la caméra a vu


class Acces:  # un accès du parking (le diagramme de classes en montre deux)
    """Un accès du parking : il possède ses équipements et déroule l'entrée et la sortie."""

    def __init__(self, parking=None):
        """Crée l'accès avec ses équipements. Sans parking donné, on prend le parking unique."""
        # les tests passent un parking monté à la main ; sans paramètre, on prend LE parking (singleton)
        self.monParking = parking if parking is not None else Parking()
        # chaque accès a ses propres équipements ; seul le parking est partagé entre les accès
        self.maCamera = Camera()
        self.maBorne = BorneTicket()
        self.telEntree = Teleporteur()
        self.telSortie = Teleporteur()   # un AUTRE objet que telEntree (vérifié par un test)
        self.monPanneau = PanneauAffichage()
        self.voitureCapturee = None      # la voiture telle que la caméra l'a vue en dernier
        self.monParking.mesAcces.append(self)   # le parking connaît ses accès

    def actionnerCamera(self, c):
        """Renvoie la voiture du client c qui se présente, ou None s'il n'y en a pas.

        C'est la première voiture du client qui n'est pas déjà dans le parking.
        La caméra relève alors sa hauteur, sa longueur et son immatriculation.
        """
        # une voiture déjà garée ne peut pas entrer une seconde fois
        # ici on ne fait que repérer la voiture, on ne la gare pas (c'est lancerProcedureEntree qui s'en charge)
        for voiture in c.mesVoitures:
            if not voiture.estDansParking:
                # « Récupérer infos voiture » : on garde les valeurs relevées par la caméra
                hauteur = self.maCamera.capturerHauteur(voiture)
                longueur = self.maCamera.capturerLongueur(voiture)
                immatriculation = self.maCamera.capturerImmatr(voiture)
                self.voitureCapturee = Voiture(immatriculation, hauteur, longueur)
                return voiture
        return None

    def actionnerPanneau(self):
        """Renvoie le texte du panneau d'affichage, calculé sur l'état actuel du parking."""
        return self.monPanneau.afficherNbPlacesDisponibles(self.monParking)

    def actualiserPanneaux(self):
        """Rafraîchit le panneau de chaque accès du parking."""
        # les places sont communes : un changement par un accès concerne tous les panneaux
        for acces in self.monParking.mesAcces:
            acces.actionnerPanneau()

    def lancerProcedureEntree(self, c):
        """Déroule l'entrée du client c et renvoie le message à lui afficher.

        Quatre chemins du diagramme « Se garer » : A super-abonné, B aucune place,
        C abonné, D client non abonné. Renvoie aussi un message s'il n'y a aucune voiture à faire entrer.
        """
        voiture = self.actionnerCamera(c)
        if voiture is None:
            return "Aucune voiture à faire entrer"
        # « Récupérer et analyser carte » : la borne donne le statut, qui choisit le chemin
        statut = self.maBorne.recupererInfosCarte(c)
        # CHEMIN A : sa place est réservée, donc on ne cherche pas de place (même si le parking est plein)
        if statut == "super-abonné":
            voiture.estDansParking = True
            voiture.addPassageSuperAbonne()   # sa trace : il n'a pas de Placement
            message = self.telEntree.teleporterVoitureSuperAbonne(voiture)
            self.actualiserPanneaux()      # les panneaux sont rafraîchis après l'entrée
            return message
        # on cherche la place avec les dimensions relevées par la caméra
        place = self.monParking.rechercherPlace(self.voitureCapturee)
        # CHEMIN B : aucune place compatible, donc pas de ticket et pas de placement
        if place is None:
            return "Aucune place disponible pour votre véhicule"
        # CHEMIN C : abonné, la borne lui propose ses services avant le ticket
        if statut == "abonné":
            services = self.maBorne.proposerServices()
            return f"{services}\n{self._garer(c, voiture, place)}"
        # CHEMIN D : non abonné, la borne propose le paiement puis les abonnements, avant le ticket
        paiement = self.maBorne.proposerTypePaiement()
        abonnements = self.maBorne.proposerAbonnements(c, self.monParking)
        return f"{paiement}\n{abonnements}\n{self._garer(c, voiture, place)}"

    def _garer(self, c, voiture, place):
        """Fin commune aux chemins C et D : ticket, téléportation, panneaux."""
        ticket = self.maBorne.delivrerTicket(c)
        self.telEntree.teleporterVoiture(voiture, place)
        self.actualiserPanneaux()          # une place de moins : les panneaux sont rafraîchis
        return f"{ticket} - place {place.idPlace}"

    def lancerProcedureSortie(self, c, immatriculation=None):
        """Rend au client une de ses voitures garées dans le parking.

        L'immatriculation identifie la voiture demandée. Sans elle, on rend la première
        voiture du client qui est dans le parking.
        """
        # les voitures du client qui sont dans le parking
        garees = [v for v in c.mesVoitures if v.estDansParking]
        # rien à rendre : on le dit, et le téléporteur de sortie n'est pas activé
        if not garees:
            return "Aucune voiture à récupérer"
        if immatriculation is None:
            voiture = garees[0]
        else:
            voiture = None
            for v in garees:
                if v.immatriculation == immatriculation:
                    voiture = v
                    break                      # plaque en double : on prend la première
            # immatriculation inconnue, voiture d'un autre client ou voiture déjà dehors
            if voiture is None:
                return "Ticket invalide"
        # c'est le téléporteur de sortie qui ramène la voiture et libère la place
        message = self.telSortie.teleporterVoitureSortie(voiture)
        self.actualiserPanneaux()          # les panneaux sont rafraîchis après la sortie
        return message

    def regarerVoiture(self, voiture, avait_une_place):
        """Fin d'une maintenance ou d'un entretien : la voiture revient dans le parking."""
        if avait_une_place:
            # la place qu'elle vient de quitter est libre, il y en a donc au moins une
            place = self.monParking.rechercherPlace(voiture)
            placement = self.telEntree.teleporterVoiture(voiture, place)
            placement.retourService = True   # la voiture est restée au parking : ce n'est pas un nouveau passage
        else:
            # pas de placement : la voiture retourne à la place réservée, comme à l'entrée super-abonné
            voiture.estDansParking = True
            self.telEntree.teleporterVoitureSuperAbonne(voiture)
        self.actualiserPanneaux()
