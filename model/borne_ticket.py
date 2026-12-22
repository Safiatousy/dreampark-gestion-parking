"""Classe BorneTicket : la borne d'un accès.

Auteur : Salim Hadji Houssam
"""


class BorneTicket:
    """Borne de l'accès : lit le statut du client, propose paiement, abonnements ou services, et délivre le ticket."""

    def recupererInfosCarte(self, c):
        """3.8 - Renvoie le statut du client c : « classique », « abonné » ou « super-abonné »."""
        # on teste le super-abonné en premier : un super-abonné est aussi abonné
        if c.estSuperAbonne:
            return "super-abonné"
        if c.estAbonne:
            return "abonné"
        return "classique"

    def proposerTypePaiement(self):
        """3.8 - Renvoie les deux modes de paiement possibles."""
        return "Paiement par carte bancaire ou en espèces"

    def proposerAbonnements(self, c, p):
        """3.8 - Renvoie les abonnements du parking p, une offre par ligne, pour un client non abonné."""
        # un client déjà abonné reçoit un message à la place de la liste
        if c.estAbonne:
            return "Aucun abonnement à proposer : le client est déjà abonné"
        lignes = [f"{ab.libelle} : {ab.prix} euros" for ab in p.mesAbonnements]
        return "\n".join(lignes)

    def proposerServices(self):
        """3.8 - Renvoie les services réservés aux abonnés (la borne ne les propose qu'à eux)."""
        return "Livraison, entretien, maintenance"

    def delivrerTicket(self, c):
        """3.8 - Renvoie le ticket du client c ; celui d'un super-abonné indique sa place réservée."""
        ticket = f"Ticket délivré à {c.nom}"
        if c.estSuperAbonne:
            ticket += " (place réservée)"
        return ticket
