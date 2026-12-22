"""Écran « Clients » : la liste des clients, leur statut (classique, abonné, super-abonné) et le formulaire pour en ajouter.

Auteur : Safiatou Sy
"""
import tkinter as tk
from tkinter import ttk

from view.widgets import BoutonColore

FOND_PAGE = "#f2f5f8"
BLANC = "#ffffff"
BORD = "#d5dce3"
TEXTE = "#1b2733"
TEXTE_DOUX = "#3d4a57"
VERT = "#0f766e"
VERT_SURVOL = "#115e59"
CLASSIQUE = "Classique (sans abonnement)"


class EcranClients(tk.Frame):
    """Un tableau des clients, une zone de statut et un formulaire « Nouveau client »."""

    def __init__(self, parent, controleur, clients, afficherMessage):
        """Construit l'écran et ses zones."""
        super().__init__(parent, bg=FOND_PAGE)
        self.controleur = controleur
        self.clients = clients
        self.afficherMessage = afficherMessage      # fonction de la fenêtre : écrit dans la zone du bas
        self.champs = {}                            # nom du champ -> StringVar

        style = ttk.Style()
        style.configure("Treeview", rowheight=28, font=("Arial", 11))
        style.configure("Treeview.Heading", font=("Arial", 10, "bold"))

        # les cartes du bas sont placées en premier (side="bottom") : si la hauteur manque,
        # c'est le tableau qui rétrécit, jamais les boutons
        carteListe = self._carte()
        tk.Label(carteListe, text="Liste des clients", bg=BLANC, fg=TEXTE,
                 font=("Arial", 13, "bold")).pack(anchor="w", pady=(0, 8))
        colonnes = ("numero", "nom", "type", "voitures", "passages")
        self.tableau = ttk.Treeview(carteListe, columns=colonnes, show="headings", height=2)
        for colonne, titre, largeur in zip(colonnes, ("N°", "Nom", "Type", "Voitures", "Passages"),
                                           (40, 130, 170, 130, 70)):    # largeurs de départ, les colonnes s'étirent
            self.tableau.heading(colonne, text=titre)
            self.tableau.column(colonne, width=largeur, anchor="w")
        self.tableau.pack(fill="both", expand=True)

        carteAbonnement = self._carte()
        tk.Label(carteAbonnement, text="Statut du client sélectionné dans la liste", bg=BLANC, fg=TEXTE,
                 font=("Arial", 13, "bold")).grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 4))
        self.champs["offreAbonnement"] = tk.StringVar()
        self.listeAbonnements = ttk.Combobox(carteAbonnement, textvariable=self.champs["offreAbonnement"],
                                             state="readonly", font=("Arial", 11), width=28)
        self.listeAbonnements.grid(row=1, column=0, sticky="w", padx=(0, 12), ipady=3)
        BoutonColore(carteAbonnement, "Appliquer ce statut", self.changerStatut, VERT, "#ffffff", VERT_SURVOL,
                     font=("Arial", 11, "bold"), padx=14, pady=6).grid(row=1, column=1)

        carteFormulaire = self._carte()
        tk.Label(carteFormulaire, text="Nouveau client", bg=BLANC, fg=TEXTE,
                 font=("Arial", 13, "bold")).grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 4))
        for colonne in range(3):
            carteFormulaire.grid_columnconfigure(colonne, weight=1)
        self._champ(carteFormulaire, "nom", "Nom", 1, 0)
        self._champ(carteFormulaire, "adresse", "Adresse", 1, 1)
        self.listeOffres = self._liste(carteFormulaire, "offre", "Type de client", 1, 2)
        self._champ(carteFormulaire, "immatriculation", "Immatriculation", 3, 0)
        self._champ(carteFormulaire, "hauteur", "Hauteur de la voiture (m, ex. 1,50)", 3, 1)
        self._champ(carteFormulaire, "longueur", "Longueur de la voiture (m, ex. 4,20)", 3, 2)
        BoutonColore(carteFormulaire, "Ajouter le client", self.ajouter, VERT, "#ffffff", VERT_SURVOL,
                     font=("Arial", 12, "bold"), padx=20, pady=4).grid(row=5, column=0, columnspan=3, sticky="w", pady=(8, 12))
        carteFormulaire.pack(side="bottom", fill="x", pady=(8, 0))
        carteAbonnement.pack(side="bottom", fill="x", pady=(8, 0))
        carteListe.pack(fill="both", expand=True)
        self.rafraichir()

    def _carte(self):
        """Renvoie un cadre blanc avec une bordure."""
        return tk.Frame(self, bg=BLANC, highlightthickness=1, highlightbackground=BORD, highlightcolor=BORD, padx=16, pady=8)

    def _champ(self, parent, cle, titre, ligne, colonne):
        """Un titre et une zone de saisie. Le texte tapé est lu à travers une StringVar."""
        tk.Label(parent, text=titre, bg=BLANC, fg=TEXTE_DOUX, font=("Arial", 10, "bold")).grid(
            row=ligne, column=colonne, sticky="w", padx=(0, 12))
        self.champs[cle] = tk.StringVar()
        tk.Entry(parent, textvariable=self.champs[cle], width=10, font=("Arial", 11), relief="flat",
                 highlightthickness=1, highlightbackground="#9aa7b4", highlightcolor=VERT).grid(
            row=ligne + 1, column=colonne, sticky="ew", padx=(0, 12), ipady=3)

    def _liste(self, parent, cle, titre, ligne, colonne):
        """Un titre et une liste déroulante (Combobox) dont on ne peut que choisir une valeur."""
        tk.Label(parent, text=titre, bg=BLANC, fg=TEXTE_DOUX, font=("Arial", 10, "bold")).grid(
            row=ligne, column=colonne, sticky="w", padx=(0, 12))
        self.champs[cle] = tk.StringVar()
        liste = ttk.Combobox(parent, textvariable=self.champs[cle], width=10, state="readonly", font=("Arial", 11))
        liste.grid(row=ligne + 1, column=colonne, sticky="ew", padx=(0, 12), ipady=3)
        return liste

    def rafraichir(self):
        """Relit les clients et les offres, et remplit le tableau."""
        offres = self.controleur.noms_offres()
        self.listeOffres.config(values=[CLASSIQUE] + offres)
        self.listeAbonnements.config(values=[CLASSIQUE] + offres)
        if not self.champs["offre"].get():
            self.champs["offre"].set(CLASSIQUE)
        if not self.champs["offreAbonnement"].get() and offres:
            self.champs["offreAbonnement"].set(offres[0])
        choisi = self._numeroChoisi()           # on retient le client sélectionné pour le re-sélectionner après
        for ligne in self.tableau.get_children():
            self.tableau.delete(ligne)
        for ligne in self.controleur.description_clients(self.clients):
            element = self.tableau.insert("", "end", values=ligne)
            if ligne[0] == choisi:
                self.tableau.selection_set(element)

    def _numeroChoisi(self):
        """Numéro du client sélectionné dans le tableau, ou None."""
        selection = self.tableau.selection()
        if not selection:
            return None
        return int(self.tableau.item(selection[0])["values"][0])

    def _clientChoisi(self):
        """Client sélectionné dans le tableau, ou None."""
        return self.controleur.trouver_client(self.clients, self._numeroChoisi())

    def changerStatut(self):
        """Donne au client sélectionné le statut choisi : classique (il se désabonne), abonné ou super-abonné."""
        client = self._clientChoisi()
        if client is None:
            self.afficherMessage("Sélectionne d'abord un client dans la liste")
            return
        statut = self.champs["offreAbonnement"].get()
        if statut == CLASSIQUE:
            self.afficherMessage(self.controleur.desabonner_client(client))
        else:
            self.afficherMessage(self.controleur.abonner_client(client, statut))
        self.rafraichir()

    def ajouter(self):
        """Envoie le formulaire au contrôleur. Si le client est accepté, on vide le formulaire."""
        offre = self.champs["offre"].get()
        client, message = self.controleur.ajouter_client(
            self.clients, self.champs["nom"].get(), self.champs["adresse"].get(),
            None if offre == CLASSIQUE else offre,
            self.champs["immatriculation"].get(), self.champs["hauteur"].get(), self.champs["longueur"].get())
        self.afficherMessage(message)
        if client is not None:
            for cle in ("nom", "adresse", "immatriculation", "hauteur", "longueur"):
                self.champs[cle].set("")
            self.rafraichir()