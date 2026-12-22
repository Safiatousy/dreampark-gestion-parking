"""Classe Client : abonnement, voitures et services du client.

Auteur : Salim Hadji Houssam
"""

from datetime import date  # la date du jour sert de date de demande quand le client demande un service
from model.voiture import Voiture  # nouvelleVoiture crée les voitures du client, donc on importe Voiture
from model.contrat import Contrat  # sAbonner crée le contrat


class Client:
    """Client du parking : classique, abonné ou super-abonné (selon son abonnement)."""

    # réponse donnée à un client classique qui demande un service
    MESSAGE_SERVICE_REFUSE = "Service refusé : il est réservé aux clients abonnés"

    def __init__(self, idClient, nom, adresse):
        """3.1 - Un client démarre sans abonnement, sans voiture, sans service."""
        self.idClient = idClient
        self.nom = nom
        self.adresse = adresse
        self.monAbonnement = None      # 0..1 abonnement, comme dans le diagramme de classes
        self.monContrat = None         # le contrat en cours, qui relie le client à son abonnement
        self.mesVoitures = []          # un client peut avoir plusieurs voitures
        self.mesServices = []          # les services demandés : maintenance, entretien, livraison

    # estAbonne, estSuperAbonne et nbFrequentations sont des attributs dérivés : on ne les range pas,
    # le @property les recalcule à chaque lecture, donc ils ne peuvent jamais être faux ni périmés
    @property
    def estAbonne(self):
        """Vrai si le client a un abonnement."""
        return self.monAbonnement is not None

    @property
    def estSuperAbonne(self):
        """Vrai si le client est abonné avec le Pack Garantie."""
        # le « and » s'arrête si estAbonne est faux : on ne lit pas estPackGar sur un abonnement None
        return self.estAbonne and self.monAbonnement.estPackGar

    @property
    def nbFrequentations(self):
        """Nombre de passages du client : la somme des passages de ses voitures."""
        # une seule règle de comptage : Voiture.nbPassages
        totale = 0
        for v in self.mesVoitures:
            totale += v.nbPassages
        return totale

    def sAbonner(self, ab):
        """3.1 - Associe l'abonnement ab au client et crée son contrat."""
        contrat = Contrat()              # le contrat commence maintenant, sans durée
        ab.addContrat(contrat)           # l'offre garde la trace de ses contrats
        # un seul abonnement à la fois : s'abonner de nouveau rompt l'ancien contrat
        self.seDesabonner()
        self.monAbonnement = ab
        self.monContrat = contrat

    def seDesabonner(self):
        """3.1 - Met fin à l'abonnement du client s'il y en a un, et rompt son contrat."""
        # sans abonnement, il n'y a pas de contrat à rompre
        if self.monContrat is not None:
            self.monContrat.rompreContrat()
        self.monContrat = None
        self.monAbonnement = None

    def nouvelleVoiture(self, imma, hautV, longV):
        """3.1 - Crée une voiture, l'ajoute au client et renvoie la voiture créée."""
        voiture = Voiture(imma, hautV, longV)
        voiture.proprietaire = self        # association « propriétaire » du diagramme de classes
        self.mesVoitures.append(voiture)
        return voiture

    def demanderMaintenance(self):
        """3.1 - Crée une demande de maintenance et l'ajoute aux services du client.

        Réservé aux abonnés : renvoie un message de refus pour un client classique.
        """
        if not self.estAbonne:
            return self.MESSAGE_SERVICE_REFUSE
        # import fait dans la méthode : les tests de Client peuvent ainsi remplacer
        # model.service par un faux module
        from model.service import Maintenance
        self.mesServices.append(Maintenance(date.today()))

    def demanderEntretien(self):
        """3.1 - Crée une demande d'entretien et l'ajoute aux services du client.

        Réservé aux abonnés : renvoie un message de refus pour un client classique.
        """
        if not self.estAbonne:
            return self.MESSAGE_SERVICE_REFUSE
        from model.service import Entretien  # import dans la méthode : même raison que demanderMaintenance
        self.mesServices.append(Entretien(date.today()))

    def demanderLivraison(self, dateLiv, heure, adresseLiv):
        """3.1 - Crée une demande de livraison (date, heure, adresse) et l'ajoute aux services du client.

        Réservé aux abonnés : renvoie un message de refus pour un client classique.
        Lève une ValueError si la date, l'heure ou l'adresse est impossible.
        """
        if not self.estAbonne:
            return self.MESSAGE_SERVICE_REFUSE
        from model.service import Livraison  # import dans la méthode : même raison que demanderMaintenance

        # date.today() est la date de la demande, dateLiv est le jour où le client veut être livré
        self.mesServices.append(Livraison(date.today(), dateLiv, heure, adresseLiv))

    def entrerParking(self, a):
        """3.1 - Demande d'entrée : lance la procédure d'entrée de l'accès a et renvoie son message."""
        # le client ne gère pas l'entrée lui-même, il passe la main à l'accès (Client -> Acces)
        return a.lancerProcedureEntree(self)
