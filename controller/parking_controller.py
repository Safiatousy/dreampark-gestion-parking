"""Classe ParkingController : le contrôleur du patron MVC.

Auteurs : Salim Hadji Houssam, Safiatou Sy
"""
import math
import re
from datetime import datetime

from model.client import Client
from model.voiturier import Voiturier
from view.edit_html import editerHtml
from view.edit_texte import editerTexte


class ParkingController:
    """Contrôleur du patron MVC : transmet les entrées et les sorties, et enchaîne les services."""

    # un nom : des lettres (accents compris), séparées par un espace, un tiret ou une apostrophe
    NOM_VALIDE = re.compile(r"[^\W\d_]+(?:[ '\-][^\W\d_]+)*")
    MESSAGE_AUCUNE_DONNEE = "Aucune donnée disponible"
    MESSAGE_SANS_STATISTIQUES = "Statistiques indisponibles : aucun objet Statistiques n'a été fourni"
    MESSAGE_SANS_DEPOT = "Sauvegarde indisponible : aucune base de données n'est branchée"
    MESSAGE_ENREGISTREMENT_BLOQUE = ("Enregistrement refusé : le chargement a échoué, "
                                     "la base existante n'est pas écrasée")

    def __init__(self, acces, statistiques=None, depot=None):
        """Garde l'accès à utiliser. On le reçoit en paramètre pour pouvoir mettre un faux accès dans les tests.

        statistiques : l'objet qui calcule les statistiques (Statistiques), ou un faux dans les tests.
        depot : l'objet qui enregistre et recharge les données (SqliteDepot), ou un faux dans les tests.
        """
        self.acces = acces
        self.statistiques = statistiques
        self.depot = depot
        self.chargementReussi = None           # None : aucun chargement tenté
        self.enregistrementReussi = False      # résultat du dernier appel à enregistrer

    def se_garer(self, client):
        """Fait entrer le client par l'accès et renvoie le message produit par la procédure d'entrée."""
        # aucune règle ici : l'entrée est entièrement gérée par le modèle
        return client.entrerParking(self.acces)

    def reprendre_voiture(self, client, immatriculation=None):
        """Demande à l'accès de rendre la voiture du client et renvoie le message obtenu."""
        # comme se_garer : aucune règle ici, c'est l'accès qui vérifie l'immatriculation
        return self.acces.lancerProcedureSortie(client, immatriculation)

    # les services
    def demander_maintenance(self, client, immatriculation):
        """La voiture sort, la maintenance est faite, puis la voiture est regarée."""
        voiture = self._trouver_voiture(client, immatriculation)
        refus = self._refus_voiture(voiture)
        if refus is not None:
            return refus
        refus = client.demanderMaintenance()     # enregistre la demande, refuse un client classique
        if refus is not None:
            return refus
        service = client.mesServices[-1]         # [-1] : la demande qui vient d'être ajoutée
        service.immatriculation = immatriculation
        # on note avant la sortie si la voiture avait un placement (aucun après une entrée en super-abonné)
        avait_une_place = voiture.placementEnCours() is not None
        self.acces.lancerProcedureSortie(client, immatriculation)
        service.effectuerMaintenance(voiture)
        self.acces.regarerVoiture(voiture, avait_une_place)
        return service.rapport

    def demander_entretien(self, client, immatriculation):
        """La voiture sort, l'entretien est fait, puis la voiture est regarée."""
        voiture = self._trouver_voiture(client, immatriculation)
        refus = self._refus_voiture(voiture)
        if refus is not None:
            return refus
        refus = client.demanderEntretien()
        if refus is not None:
            return refus
        service = client.mesServices[-1]
        service.immatriculation = immatriculation
        avait_une_place = voiture.placementEnCours() is not None
        self.acces.lancerProcedureSortie(client, immatriculation)
        service.effectuerEntretien()
        self.acces.regarerVoiture(voiture, avait_une_place)
        return service.rapport

    def demander_livraison(self, client, immatriculation, dateLiv, heure, adresseLiv, voiturier):
        """La voiture sort, puis le voiturier la livre. Elle n'est pas regarée."""
        voiture = self._trouver_voiture(client, immatriculation)
        refus = self._refus_voiture(voiture)
        if refus is not None:
            return refus
        if voiturier is None:                    # à vérifier avant que la voiture ne sorte
            return "Service refusé : aucun voiturier pour la livraison"
        try:
            refus = client.demanderLivraison(dateLiv, heure, adresseLiv)
        except ValueError as erreur:             # date, heure ou adresse impossible
            return f"Service refusé : {erreur}"
        if refus is not None:
            return refus
        service = client.mesServices[-1]
        service.immatriculation = immatriculation
        service.voiturier = voiturier            # association Livraison - Voiturier du diagramme
        self.acces.lancerProcedureSortie(client, immatriculation)
        confirmation = voiturier.livrerVoiture(voiture, dateLiv, heure)
        service.effectuerLivraison()
        return f"{confirmation}\n{service.rapport}"

    def _trouver_voiture(self, client, immatriculation):
        """Renvoie la voiture du client qui porte cette immatriculation, ou None."""
        for voiture in client.mesVoitures:
            if voiture.immatriculation == immatriculation:
                return voiture
        return None

    def _refus_voiture(self, voiture):
        """Renvoie le message de refus, ou None si le service peut porter sur cette voiture."""
        if voiture is None:
            return "Service refusé : cette voiture n'appartient pas au client"
        if not voiture.estDansParking:
            return "Service refusé : la voiture n'est pas dans le parking"
        return None

    # les statistiques
    def consulter_statistiques(self, seuil=3):
        """Renvoie les statistiques sous forme de texte, ou un message s'il n'y a aucune donnée."""
        if self.statistiques is None:
            return self.MESSAGE_SANS_STATISTIQUES
        resultats = self._resultats(seuil)
        if not any(resultats.values()):
            return self.MESSAGE_AUCUNE_DONNEE
        return editerTexte(resultats)

    def editer_statistiques(self, format_edition, chemin, seuil=3):
        """Écrit les statistiques dans un fichier ("texte", "html" ou "excel") et renvoie un message."""
        if self.statistiques is None:
            return self.MESSAGE_SANS_STATISTIQUES
        if format_edition not in ("texte", "html", "excel"):
            return f"Format inconnu : {format_edition}"
        resultats = self._resultats(seuil)
        if not any(resultats.values()):
            return self.MESSAGE_AUCUNE_DONNEE
        if format_edition == "texte":
            self._ecrire(chemin, editerTexte(resultats))
        elif format_edition == "html":
            self._ecrire(chemin, editerHtml(resultats))
        else:
            try:
                from view.edit_excel import editerExcel   # ici et pas en haut : sans openpyxl, le reste marche
            except ImportError:
                return "Édition Excel impossible : openpyxl n'est pas installé"
            editerExcel(resultats, chemin)
        return f"Statistiques écrites dans {chemin}"

    def _resultats(self, seuil):
        """Assemble les statistiques : {titre : {nom : nombre}}."""
        s = self.statistiques
        return {
            "Passages par voiture": s.passagesParVoiture(),
            "Passages par client": s.passagesParClient(),
            "Passages par niveau": s.passagesParNiveau(),
            "Activité par service": s.activiteParService(),
            "Clients réguliers": s.clientsReguliers(seuil),
        }

    def _ecrire(self, chemin, contenu):
        """Écrit le contenu dans un fichier texte (UTF-8, pour les accents)."""
        with open(chemin, "w", encoding="utf-8") as fichier:
            fichier.write(contenu)

    # la couleur des messages
    MOTS_ERREUR = ("refusé", "refusée", "impossible", "invalide", "inconnu", "Aucune place", "Aucune voiture",
                   "n'appartient pas", "n'est pas dans le parking")
    MOTS_ATTENTION = ("Sélectionne", "Choisis", "Aucune donnée", "indisponible", "Aucun abonnement",
                      "déjà", "n'a pas d'abonnement")

    def niveau_message(self, texte):
        """Renvoie le niveau d'un message : "erreur", "attention" ou "succes" (la ligne la plus grave l'emporte)."""
        if any(mot in texte for mot in self.MOTS_ERREUR):
            return "erreur"
        if any(mot in texte for mot in self.MOTS_ATTENTION):
            return "attention"
        return "succes"

    # le panneau d'affichage
    def texte_panneau(self):
        """Renvoie le texte du panneau : le nombre de places libres, calculé sur l'état actuel du parking."""
        # la règle d'affichage est celle de PanneauAffichage : on passe par l'accès
        return self.acces.actionnerPanneau()

    # le tableau de bord
    def resume_parking(self, clients):
        """Rassemble les chiffres du tableau de bord et l'état de chaque place, niveau par niveau."""
        parking = self.acces.monParking
        niveaux = {}                      # {"A": [("A1", True), ("A2", False), ...]} : True = libre
        for place in parking.mesPlaces:
            niveaux.setdefault(place.niveau, []).append((place.idPlace, place.estLibre))
        presentes = 0
        for client in clients:
            for voiture in client.mesVoitures:
                if voiture.estDansParking:
                    presentes += 1
        return {
            "libres": parking.nbPlacesLibres,
            "total": len(parking.mesPlaces),
            "voituresPresentes": presentes,
            "passages": sum(client.nbFrequentations for client in clients),
            "clients": len(clients),
            "niveaux": niveaux,
        }

    # les clients
    def noms_offres(self):
        """Renvoie les libellés des offres d'abonnement du parking."""
        return [offre.libelle for offre in self.acces.monParking.mesAbonnements]

    def type_client(self, client):
        """Renvoie le type du client en texte : Classique, Abonné ou Super-abonné."""
        if client.estSuperAbonne:
            return "Super-abonné"
        if client.estAbonne:
            return "Abonné"
        return "Classique"

    def description_clients(self, clients):
        """Renvoie une ligne par client : (numéro, nom, type, immatriculations, passages)."""
        lignes = []
        for client in clients:
            plaques = ", ".join(voiture.immatriculation for voiture in client.mesVoitures)
            lignes.append((client.idClient, client.nom, self.type_client(client), plaques,
                           client.nbFrequentations))
        return lignes

    def ajouter_client(self, clients, nom, adresse, offre, immatriculation, hauteur, longueur):
        """Crée un client avec sa première voiture et l'ajoute à la liste clients.

        offre : le libellé de l'offre d'abonnement, ou None pour un client classique.
        Si le client est déjà enregistré (même nom et même adresse), on n'en crée pas un deuxième :
        la voiture est ajoutée à son compte et son abonnement n'est pas modifié.
        Renvoie (client, message). Le client vaut None si la demande est refusée (rien n'est ajouté).
        """
        nom = " ".join(nom.split())            # espaces en trop retirés
        adresse = " ".join(adresse.split())
        if not nom:
            return None, "Client refusé : le nom est obligatoire"
        if not self.NOM_VALIDE.fullmatch(nom):
            return None, "Client refusé : le nom ne doit contenir que des lettres"
        if not adresse:
            return None, "Client refusé : l'adresse est obligatoire"
        voiture, erreur = self._lire_voiture(clients, immatriculation, hauteur, longueur, "Client refusé")
        if erreur is not None:
            return None, erreur
        abonnement = None
        if offre is not None:
            abonnement = self._trouver_offre(offre)
            if abonnement is None:
                return None, f"Client refusé : offre inconnue ({offre})"
        existant = self._client_enregistre(clients, nom, adresse)
        if existant is not None:        # pas de deuxième fiche pour la même personne
            existant.nouvelleVoiture(*voiture)
            message = (f"{existant.nom} est déjà enregistré (n°{existant.idClient}) : "
                       f"la voiture {voiture[0]} est ajoutée à son compte")
            if abonnement is not None:
                message += " (son abonnement n'est pas modifié)"
            return existant, message
        # default=0 : la liste vide a pour dernier numéro 0, le premier client aura donc le numéro 1
        numero = max((c.idClient for c in clients), default=0) + 1
        client = Client(numero, nom, adresse)
        client.nouvelleVoiture(*voiture)
        if abonnement is not None:
            client.sAbonner(abonnement)
        clients.append(client)
        return client, f"Client {nom} (n°{numero}) ajouté : {self.type_client(client)}"

    def ajouter_voiture(self, clients, client, immatriculation, hauteur, longueur):
        """Ajoute une voiture à un client déjà enregistré. Renvoie (voiture, message), voiture vaut None si refus."""
        voiture, erreur = self._lire_voiture(clients, immatriculation, hauteur, longueur, "Voiture refusée")
        if erreur is not None:
            return None, erreur
        nouvelle = client.nouvelleVoiture(*voiture)
        return nouvelle, f"Voiture {voiture[0]} ajoutée au compte de {client.nom}"

    def _lire_voiture(self, clients, immatriculation, hauteur, longueur, refus):
        """Vérifie la saisie d'une voiture. Renvoie ((immatriculation, hauteur, longueur), None) ou (None, message)."""
        immatriculation = immatriculation.strip().upper()
        if not immatriculation:
            return None, f"{refus} : l'immatriculation est obligatoire"
        try:
            # la virgule française est acceptée : 1,50 devient 1.50
            hauteur = float(str(hauteur).replace(",", "."))
            longueur = float(str(longueur).replace(",", "."))
        except ValueError:
            return None, f"{refus} : la hauteur et la longueur doivent être des nombres"
        # float() accepte « nan » et « inf » : ce ne sont pas des dimensions
        if not math.isfinite(hauteur) or not math.isfinite(longueur):
            return None, f"{refus} : la hauteur et la longueur doivent être des nombres finis"
        if hauteur <= 0 or longueur <= 0:
            return None, f"{refus} : la hauteur et la longueur doivent être positives"
        for autre in clients:
            for voiture in autre.mesVoitures:
                if voiture.immatriculation == immatriculation:
                    return None, f"{refus} : l'immatriculation {immatriculation} existe déjà"
        return (immatriculation, hauteur, longueur), None

    def _client_enregistre(self, clients, nom, adresse):
        """Renvoie le client déjà enregistré avec ce nom et cette adresse (majuscules ignorées), ou None."""
        cle = (nom.casefold(), adresse.casefold())          # nom et adresse arrivent déjà nettoyés
        for client in clients:
            if (client.nom.casefold(), client.adresse.casefold()) == cle:
                return client
        return None

    def _trouver_offre(self, libelle):
        """Renvoie l'offre d'abonnement qui porte ce libellé, ou None."""
        for offre in self.acces.monParking.mesAbonnements:
            if offre.libelle == libelle:
                return offre
        return None

    def trouver_client(self, clients, numero):
        """Renvoie le client qui porte ce numéro, ou None."""
        for client in clients:
            if client.idClient == numero:
                return client
        return None

    # les écrans Se garer et Reprendre la voiture
    def libelle_client(self, client):
        """Renvoie le client en texte : « Nom (n°id) »."""
        return f"{client.nom} (n°{client.idClient})"

    def etat_voitures(self, client):
        """Renvoie une ligne par voiture du client : (immatriculation, hauteur, longueur, état)."""
        lignes = []
        for voiture in client.mesVoitures:
            etat = "Dans le parking" if voiture.estDansParking else "Dehors"
            lignes.append((voiture.immatriculation, voiture.hauteur, voiture.longueur, etat))
        return lignes

    # l'écran Services
    def voitures_garees(self, client):
        """Renvoie les immatriculations des voitures du client qui sont dans le parking."""
        return [voiture.immatriculation for voiture in client.mesVoitures if voiture.estDansParking]

    def demander_service(self, client, service, immatriculation, dateTexte="", heureTexte="",
                         adresse="", numVoiturier=""):
        """Traduit les textes saisis, puis demande le service : "maintenance", "entretien" ou "livraison"."""
        if service == "maintenance":
            return self.demander_maintenance(client, immatriculation)
        if service == "entretien":
            return self.demander_entretien(client, immatriculation)
        if service != "livraison":
            return f"Service inconnu : {service}"
        try:
            dateLiv = datetime.strptime(dateTexte.strip(), "%d/%m/%Y").date()   # jj/mm/aaaa -> date
        except ValueError:
            return "Service refusé : la date doit être au format jj/mm/aaaa"
        try:
            heure = int(heureTexte.strip())
            numero = int(numVoiturier.strip())
        except ValueError:
            return "Service refusé : l'heure et le numéro du voiturier doivent être des nombres entiers"
        return self.demander_livraison(client, immatriculation, dateLiv, heure, adresse, Voiturier(numero))

    # l'écran Statistiques
    MESSAGE_SEUIL_INVALIDE = "Seuil invalide : entre un nombre entier supérieur ou égal à 1"

    def lire_seuil(self, seuilTexte):
        """Renvoie le seuil en nombre entier, ou None si le texte n'est pas un entier supérieur ou égal à 1."""
        try:
            seuil = int(seuilTexte.strip())
        except ValueError:
            return None
        return seuil if seuil >= 1 else None

    def afficher_statistiques(self, seuilTexte):
        """Lit le seuil saisi, puis renvoie les statistiques en texte (ou un message d'erreur)."""
        seuil = self.lire_seuil(seuilTexte)
        if seuil is None:
            return self.MESSAGE_SEUIL_INVALIDE
        return self.consulter_statistiques(seuil)

    def exporter_statistiques(self, format_edition, chemin, seuilTexte):
        """Lit le seuil saisi, puis écrit les statistiques dans un fichier et renvoie un message."""
        seuil = self.lire_seuil(seuilTexte)
        if seuil is None:
            return self.MESSAGE_SEUIL_INVALIDE
        return self.editer_statistiques(format_edition, chemin, seuil)

    # l'abonnement et la borne
    MODES_PAIEMENT = ("Carte bancaire", "Espèces")      # « CB ou espèces » dans le diagramme d'activité

    def abonner_client(self, client, offre):
        """Abonne le client à l'offre donnée (par son libellé). S'il avait déjà un abonnement, il est remplacé."""
        abonnement = self._trouver_offre(offre)
        if abonnement is None:
            return f"Abonnement refusé : offre inconnue ({offre})"
        if client.monAbonnement is abonnement:
            return f"{client.nom} a déjà l'offre {offre}"
        client.sAbonner(abonnement)         # le modèle rompt l'ancien contrat et crée le nouveau
        return f"{client.nom} est maintenant : {self.type_client(client)}"

    def desabonner_client(self, client):
        """Met fin à l'abonnement du client (ce qui le désinscrit aussi du Pack Garantie)."""
        if not client.estAbonne:
            return f"{client.nom} n'a pas d'abonnement"
        client.seDesabonner()
        return f"{client.nom} n'est plus abonné"

    def se_garer_avec_choix(self, client, paiement=None, offre=None):
        """Fait entrer le client, puis note les choix faits à la borne par un client non abonné.

        paiement : « Carte bancaire » ou « Espèces » (ou None). offre : libellé de l'abonnement choisi (ou None).
        Un client déjà abonné n'a pas ces choix à faire, et une entrée refusée n'en enregistre aucun.
        """
        etait_abonne = client.estAbonne
        avant = self._nb_garees(client)
        message = self.se_garer(client)
        if etait_abonne or self._nb_garees(client) == avant:
            return message
        lignes = [message]
        if paiement in self.MODES_PAIEMENT:
            lignes.append(f"Mode de paiement choisi : {paiement}")
        if offre is not None:
            lignes.append(self.abonner_client(client, offre))
        return "\n".join(lignes)

    def proposer_borne(self, client):
        """Faut-il proposer les choix de la borne (paiement, abonnement) à ce client ?

        Oui pour un client non abonné, et tant qu'aucun client n'est choisi (None).
        """
        return client is None or not client.estAbonne

    def _nb_garees(self, client):
        """Nombre de voitures du client qui sont dans le parking."""
        return sum(1 for voiture in client.mesVoitures if voiture.estDansParking)

    # la sauvegarde
    def enregistrer(self, clients):
        """Enregistre le parking et les clients dans la base, et renvoie un message.

        Refuse d'écrire si le dernier chargement a échoué : l'état en mémoire n'est pas complet.
        """
        self.enregistrementReussi = False
        if self.depot is None:
            return self.MESSAGE_SANS_DEPOT
        if self.chargementReussi is False:
            return self.MESSAGE_ENREGISTREMENT_BLOQUE
        try:
            self.depot.enregistrer(self.acces.monParking, clients)
        except Exception as erreur:      # quelle que soit l'erreur, l'application continue
            return f"Enregistrement impossible : {erreur}"
        self.enregistrementReussi = True
        return "Données enregistrées"

    def charger(self, clients):
        """Remplace les données en mémoire par celles de la base, et renvoie un message."""
        if self.depot is None:
            return self.MESSAGE_SANS_DEPOT
        try:
            self.depot.charger(self.acces.monParking, clients)
        except Exception as erreur:      # quelle que soit l'erreur, l'application continue
            self.chargementReussi = False
            return f"Chargement impossible : {erreur}"
        self.chargementReussi = True
        return f"Données chargées : {len(clients)} client(s)"

    def fermer(self):
        """Ferme la base de données, s'il y en a une."""
        if self.depot is not None:
            self.depot.fermer()