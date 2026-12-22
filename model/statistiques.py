"""Classe Statistiques : calcule les statistiques sur l'activité du parking.

Auteur : Safiatou Sy
"""

from model.service import Maintenance, Entretien, Livraison  # pour reconnaître le type de chaque service


class Statistiques:
    """Calcule des statistiques à partir des passages et des services enregistrés.

    Chaque méthode renvoie un dictionnaire, vide s'il n'y a rien à compter. Rien n'est rangé :
    les chiffres sont recalculés à chaque appel, donc toujours à jour.
    """

    def __init__(self, parking, clients):
        """Garde le parking et la liste des clients à étudier. Lève une ValueError si l'un des deux manque."""
        # on refuse None tout de suite, comme addPlacementV et addContrat
        if parking is None or clients is None:
            raise ValueError("Le parking et la liste des clients sont obligatoires.")
        self.monParking = parking
        # on garde la liste elle-même, pas une copie : un client ajouté plus tard est pris en compte
        self.mesClients = clients

    def _nomClient(self, client):
        """Clé d'un client dans les dictionnaires : « Nom (n°id) », car deux clients peuvent avoir le même nom."""
        return f"{client.nom} (n°{client.idClient})"

    def passagesParVoiture(self):
        """Renvoie {immatriculation: nombre de passages}, pour les voitures qui ont au moins un passage."""
        resultat = {}
        for client in self.mesClients:
            for voiture in client.mesVoitures:
                nb = voiture.nbPassages    # la règle de comptage est celle de Voiture (retours de service exclus)
                if nb >= 1:
                    # get(..., 0) : si la plaque est déjà dans le dictionnaire, on additionne
                    resultat[voiture.immatriculation] = resultat.get(voiture.immatriculation, 0) + nb
        return resultat

    def passagesParClient(self):
        """Renvoie {"Nom (n°id)": nombre de passages}, pour les clients qui ont au moins un passage."""
        resultat = {}
        for client in self.mesClients:
            nb = client.nbFrequentations    # somme des passages de toutes ses voitures
            if nb >= 1:
                resultat[self._nomClient(client)] = nb
        return resultat

    def passagesParNiveau(self):
        """Renvoie {niveau: nombre de passages}, pour les niveaux où une voiture s'est garée.

        Un super-abonné n'a pas de place, donc pas de niveau : il n'est pas compté ici.
        """
        resultat = {}
        for place in self.monParking.mesPlaces:
            for placement in place.mesPlacements:
                # un retour de service n'est pas un nouveau passage (même règle que Voiture.nbPassages)
                if not placement.retourService:
                    resultat[place.niveau] = resultat.get(place.niveau, 0) + 1
        return resultat

    def activiteParService(self):
        """Renvoie {"Maintenance": n, "Entretien": n, "Livraison": n}, sans les services jamais demandés."""
        comptes = {"Maintenance": 0, "Entretien": 0, "Livraison": 0}
        for client in self.mesClients:
            for service in client.mesServices:
                # isinstance : vrai si le service est de ce type (Maintenance, Entretien ou Livraison)
                if isinstance(service, Maintenance):
                    comptes["Maintenance"] += 1
                elif isinstance(service, Entretien):
                    comptes["Entretien"] += 1
                elif isinstance(service, Livraison):
                    comptes["Livraison"] += 1
        # on ne garde que les services demandés au moins une fois
        resultat = {}
        for nom, nb in comptes.items():
            if nb >= 1:
                resultat[nom] = nb
        return resultat

    def clientsReguliers(self, seuil=3):
        """Renvoie {"Nom (n°id)": passages} pour les clients NON abonnés qui ont au moins `seuil` passages.

        Ce sont ceux à qui proposer un abonnement. Lève une ValueError si le seuil n'est pas un entier d'au moins 1.
        """
        # type(...) is not int : refuse aussi un texte comme "3" ou un nombre à virgule
        if type(seuil) is not int or seuil < 1:
            raise ValueError("Le seuil doit être un entier d'au moins 1.")
        resultat = {}
        for client in self.mesClients:
            # un abonné a déjà ce qu'on veut lui proposer : on ne le retient pas
            if not client.estAbonne and client.nbFrequentations >= seuil:
                resultat[self._nomClient(client)] = client.nbFrequentations
        return resultat