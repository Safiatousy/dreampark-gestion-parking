"""Classe Abonnement : une offre d'abonnement du parking.

Auteurs : Safiatou Sy
"""


class Abonnement:
    """Une offre d'abonnement du parking : standard ou Pack Garantie.

    Pas de sous-classes : les offres sont de simples instances, seuls le libellé et le prix changent.
    """

    def __init__(self, libelle, prix, estPackGar=False):
        """Crée une offre. estPackGar vaut False par défaut (offre ordinaire)."""
        self.libelle = libelle        # le nom de l'offre, ex. "Pack Garantie"
        self.prix = prix
        self.estPackGar = estPackGar  # vrai pour le Pack Garantie : il donne le statut de super-abonné
        self.mesContrats = []         # les contrats souscrits pour cette offre

    def addContrat(self, contrat):
        """Ajoute le contrat à l'offre. Lève une ValueError si contrat vaut None."""
        if contrat is None:
            # on refuse None tout de suite pour ne pas le ranger dans la liste
            raise ValueError("Le contrat ne peut pas être None.")
        self.mesContrats.append(contrat)