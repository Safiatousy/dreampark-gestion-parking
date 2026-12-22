"""Classe Contrat : le contrat d'un abonnement.

Auteurs : Safiatou Sy
"""

from datetime import datetime


class Contrat:
    """Un contrat entre un client et le parking, avec une date de début et une date de fin."""

    def __init__(self, dateDebut=None, dateFin=None):
        """Crée un contrat. Sans dateDebut, on prend l'instant présent. Sans dateFin, il est en cours."""
        # le contrat commence maintenant si on ne donne pas de date
        self.dateDebut = dateDebut if dateDebut is not None else datetime.now()
        self.dateFin = dateFin    # None tant que le contrat n'est pas terminé

    # attribut dérivé (/estEnCours dans le diagramme) : on le calcule à partir de dateFin
    @property
    def estEnCours(self):
        """Vrai tant que le contrat n'a pas de date de fin."""
        return self.dateFin is None

    def rompreContrat(self):
        """3.12 - Met fin au contrat : on note la date de fin.

        Renvoie True si c'est fait, False si le contrat était déjà terminé (rien n'est modifié).
        """
        if not self.estEnCours:
            return False          # on garde la première date de fin
        self.dateFin = datetime.now()
        return True
