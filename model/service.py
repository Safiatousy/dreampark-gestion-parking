"""Classes Service, Maintenance, Entretien et Livraison.

Auteur : Salim Hadji Houssam
"""

from datetime import date


class Service:
    """Une demande de service d'un client : on garde sa date, et le rapport une fois fait."""

    def __init__(self, dateDemande):
        """Crée une demande pas encore effectuée."""
        self.dateDemande = dateDemande   # le jour où le client a fait la demande
        self.dateService = None          # vide tant que le service n'est pas effectué
        self.rapport = None              # idem : le rapport n'existe qu'après le service
        self.immatriculation = None      # la voiture concernée, renseignée par le contrôleur


class Maintenance(Service):
    """Une demande de maintenance sur la voiture d'un client."""

    def effectuerMaintenance(self, v):
        """Effectue la maintenance de la voiture v : on date le service et on écrit le rapport."""
        self.dateService = date.today()
        self.rapport = f"Maintenance effectuée sur la voiture {v.immatriculation}"


class Entretien(Service):
    """Une demande d'entretien."""

    def effectuerEntretien(self):
        """Effectue l'entretien : on date le service et on écrit le rapport."""
        self.dateService = date.today()
        self.rapport = "Entretien effectué"


class Livraison(Service):
    """Une demande de livraison de la voiture, à une date, une heure et une adresse données."""

    def __init__(self, dateDemande, dateLiv, heure, adresseLiv, voiturier=None):
        """Crée la demande. Lève une ValueError si la date, l'heure ou l'adresse est impossible."""
        # on refuse la demande tout de suite, avant que la voiture ne sorte du parking
        # type(...) refuse un texte, et aussi un datetime (une date avec une heure)
        if type(dateLiv) is not date or dateLiv < dateDemande:
            raise ValueError("La date de livraison doit être une date, à partir du jour de la demande.")
        # l'heure doit être un entier : « 18 » en texte et 18.5 sont refusés
        if type(heure) is not int or not 0 <= heure <= 23:
            raise ValueError("L'heure doit être un nombre entier entre 0 et 23.")
        if adresseLiv is None or adresseLiv.strip() == "":   # strip enlève les espaces
            raise ValueError("L'adresse de livraison est vide.")
        super().__init__(dateDemande)    # la date de demande et les champs vides viennent de Service
        self.dateLiv = dateLiv           # le jour où le client veut être livré
        self.heure = heure               # l'heure demandée
        self.adresseLiv = adresseLiv     # l'adresse où livrer la voiture
        self.voiturier = voiturier       # le voiturier qui fait la livraison, None tant qu'il n'est pas connu

    def effectuerLivraison(self):
        """Effectue la livraison : on date le service et on note ce qui a été fait."""
        self.dateService = date.today()
        self.rapport = (f"Livraison effectuée le {self.dateLiv} à {self.heure} h "
                        f"à l'adresse {self.adresseLiv}")
