"""Classe Parking : le parking unique et ses places.

Auteurs : Safiatou Sy
"""

from model.place import Place  # le parking fabrique ses places, donc il importe Place


class Parking:
    """Le parking DreamPark. Il n'existe qu'en un seul exemplaire (patron Singleton)."""
    # (longueur, hauteur) en mètres, un couple par niveau : A, puis B, puis C
    # toutes les places d'un même niveau ont les mêmes dimensions (notre choix)
    DIMENSIONS_PAR_NIVEAU = [(4.5, 1.8), (5.0, 2.0), (5.5, 2.5)]
    _instance = None  # attribut de CLASSE : garde l'unique parking, None tant qu'il n'est pas créé

    # __new__ s'exécute avant __init__ : c'est ici qu'on choisit entre fabriquer un parking
    # ou rendre celui qui existe déjà (c'est ce qui fait le singleton)
    def __new__(cls, *args, **kwargs):
        """Renvoie le parking unique ; le fabrique au premier appel."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialise = False  # drapeau : __init__ n'a pas encore tourné
        return cls._instance

    def __init__(self, nbNiveaux=3, nbPlacesParNiveau=10, prix=2.0):
        """Crée le parking avec ses places. Si le parking existe déjà, rien ne change."""
        # Python rappelle __init__ à chaque Parking() : sans ce test, les places seraient recréées
        # à zéro et les paramètres du premier appel seraient perdus
        if self._initialise:
            return
        self.nbNiveaux = nbNiveaux                  # nombre de niveaux : A, B, C...
        self.nbPlacesParNiveau = nbPlacesParNiveau  # nombre de places dans chaque niveau
        self.prix = prix                            # tarif de stationnement
        self.mesPlaces = []
        self.mesAbonnements = []                    # les offres d'abonnement du parking
        self.mesAcces = []                          # les accès du parking (accès1 et accès2 du diagramme)
        self._creerPlaces()
        self._initialise = True

    def _creerPlaces(self):
        """Fabrique les places : nbPlacesParNiveau places dans chacun des nbNiveaux niveaux."""
        for i in range(self.nbNiveaux):
            niveau = chr(ord("A") + i)  # ord("A") vaut 65, donc i=0 -> "A", i=1 -> "B"...
            # le % fait recommencer la liste de dimensions s'il y a plus de niveaux que de couples
            longueur, hauteur = self.DIMENSIONS_PAR_NIVEAU[i % len(self.DIMENSIONS_PAR_NIVEAU)]
            for numero in range(1, self.nbPlacesParNiveau + 1):
                self.mesPlaces.append(Place(numero, niveau, longueur, hauteur))

    @classmethod  # méthode de CLASSE : on l'appelle avec Parking.reset(), sans parking existant
    def reset(cls):
        """Oublie le parking unique : le prochain Parking() en créera un neuf (utilisé par les tests)."""
        cls._instance = None

    def ajouterPlace(self, place):
        """Ajoute une place déjà construite (les tests s'en servent pour monter un parking à la main)."""
        self.mesPlaces.append(place)

    # @property : valeur recalculée à chaque lecture, donc toujours juste après une entrée de voiture
    @property
    def nbPlacesLibres(self):
        """Nombre de places libres dans tout le parking."""
        compteur = 0
        for place in self.mesPlaces:
            if place.estLibre:
                compteur += 1
        return compteur

    def _estCompatible(self, place, voiture):  # le _ au début : usage interne à la classe
        """Vrai si la place est libre et assez grande pour la voiture."""
        # >= : une voiture qui a exactement les dimensions de la place rentre pile
        return (place.estLibre
                and place.longueur >= voiture.longueur
                and place.hauteur >= voiture.hauteur)

    def rechercherPlace(self, v):
        """Renvoie la première place libre assez grande pour la voiture v, ou None s'il n'y en a pas.

        Elle ne modifie rien : c'est le Teleporteur qui occupe la place ensuite.
        """
        # on prend la première qui convient, dans l'ordre de la liste (A1, A2, ...)
        for place in self.mesPlaces:
            if self._estCompatible(place, v):
                return place
        return None  # None peut vouloir dire « parking plein » ou « places libres mais trop petites »

    def NbPlacesLibresParNiveau(self, niveau):
        """Nombre de places libres du niveau donné (ex. "A"). Renvoie 0 si le niveau n'existe pas."""
        compteur = 0
        for place in self.mesPlaces:
            if place.niveau == niveau and place.estLibre:
                compteur += 1
        return compteur

    def addAbonnement(self, ab):
        """Ajoute l'offre d'abonnement ab. Si une offre de même libellé existe, ab la remplace."""
        # enumerate donne à chaque tour la position i et l'offre existante
        for i, existant in enumerate(self.mesAbonnements):
            # même libellé = même offre : on remplace pour ne pas avoir de doublon
            if existant.libelle == ab.libelle:
                self.mesAbonnements[i] = ab
                return
        self.mesAbonnements.append(ab)
