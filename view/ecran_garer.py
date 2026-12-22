"""Écran « Se garer » : on choisit un client et on fait entrer sa voiture.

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


class EcranGarer(tk.Frame):
    """Choix du client, état de ses voitures, choix de la borne, bouton Entrer."""

    def __init__(self, parent, controleur, clients, afficherMessage, apresAction):
        """Construit l'écran et ses zones."""
        super().__init__(parent, bg=FOND_PAGE)
        self.controleur = controleur
        self.clients = clients
        self.afficherMessage = afficherMessage      # écrit dans la zone de messages du bas
        self.apresAction = apresAction              # appelée après une entrée : met à jour le panneau
        self.parLibelle = {}                        # "Nom (n°1)" -> client

        carte = tk.Frame(self, bg=BLANC, highlightthickness=1, highlightbackground=BORD, highlightcolor=BORD, padx=16, pady=8)
        carte.pack(fill="both", expand=True)
        tk.Label(carte, text="Faire entrer une voiture", bg=BLANC, fg=TEXTE,
                 font=("Arial", 13, "bold")).pack(anchor="w", pady=(0, 4))
        tk.Label(carte, text="Client", bg=BLANC, fg=TEXTE_DOUX, font=("Arial", 10, "bold")).pack(anchor="w")
        self.choix = tk.StringVar()
        self.liste = ttk.Combobox(carte, textvariable=self.choix, state="readonly", font=("Arial", 11))
        self.liste.pack(fill="x", pady=(2, 6), ipady=3)
        # un clic sur un autre client met à jour le tableau de ses voitures
        self.liste.bind("<<ComboboxSelected>>", lambda evenement: self._afficherVoitures())

        colonnes = ("immatriculation", "hauteur", "longueur", "etat")
        self.tableau = ttk.Treeview(carte, columns=colonnes, show="headings", height=2)
        for colonne, titre, largeur in zip(colonnes, ("Immatriculation", "Hauteur (m)", "Longueur (m)", "État"),
                                           (150, 100, 100, 150)):
            self.tableau.heading(colonne, text=titre)
            self.tableau.column(colonne, width=largeur, anchor="w")

        # les choix de la borne pour un client non abonné (diagramme « Se garer »)
        borne = tk.Frame(carte, bg=BLANC)
        tk.Label(borne, text="À la borne (clients non abonnés)", bg=BLANC, fg=TEXTE_DOUX,
                 font=("Arial", 10, "bold")).grid(row=0, column=0, columnspan=2, sticky="w")
        self.paiement = tk.StringVar(value=self.controleur.MODES_PAIEMENT[0])
        self.listePaiement = ttk.Combobox(borne, textvariable=self.paiement, state="readonly",
                                          values=list(self.controleur.MODES_PAIEMENT), font=("Arial", 11), width=22)
        self.listePaiement.grid(row=1, column=0, sticky="w", padx=(0, 12), pady=(2, 0), ipady=3)
        self.offre = tk.StringVar()
        self.listeOffres = ttk.Combobox(borne, textvariable=self.offre, state="readonly", font=("Arial", 11),
                                        width=26)
        self.listeOffres.grid(row=1, column=1, sticky="w", pady=(2, 0), ipady=3)
        tk.Label(borne, text="Mode de paiement, puis abonnement (facultatif). Les clients abonnés trouvent "
                             "leurs services dans l'onglet Services.", bg=BLANC, fg=TEXTE_DOUX,
                 wraplength=580, justify="left", font=("Arial", 9)).grid(row=2, column=0, columnspan=2, sticky="w", pady=(4, 0))

        camera = tk.Label(carte, text="La caméra relève l'immatriculation, la hauteur et la longueur de la première "
                                      "voiture du client qui n'est pas déjà dans le parking, puis le "
                                      "téléporteur la gare.", bg=BLANC, fg=TEXTE_DOUX, font=("Arial", 10),
                          wraplength=580, justify="left")
        bouton = BoutonColore(carte, "Entrer dans le parking", self.entrer, VERT, "#ffffff", VERT_SURVOL,
                              font=("Arial", 12, "bold"), padx=20, pady=6)
        # le bas est placé en premier (side="bottom") : si la hauteur manque, c'est le tableau qui rétrécit
        bouton.pack(side="bottom", anchor="w")
        camera.pack(side="bottom", anchor="w", pady=(4, 6))
        borne.pack(side="bottom", fill="x", pady=(6, 0))
        self.tableau.pack(fill="both", expand=True)
        self.rafraichir()

    def rafraichir(self):
        """Relit la liste des clients (il peut y en avoir de nouveaux) et le tableau des voitures."""
        self.parLibelle = {self.controleur.libelle_client(c): c for c in self.clients}
        self.liste.config(values=list(self.parLibelle))
        if self.choix.get() not in self.parLibelle:
            self.choix.set("")
        self._afficherVoitures()

    def _clientChoisi(self):
        """Client choisi dans la liste, ou None."""
        return self.parLibelle.get(self.choix.get())

    def _afficherVoitures(self):
        """Remplit le tableau avec les voitures du client choisi."""
        for ligne in self.tableau.get_children():
            self.tableau.delete(ligne)
        client = self._clientChoisi()
        if client is not None:
            for ligne in self.controleur.etat_voitures(client):
                self.tableau.insert("", "end", values=ligne)
        self._majChoixBorne(client)

    def _majChoixBorne(self, client):
        """Remet l'offre à « Aucun abonnement » et grise les choix de la borne s'ils ne sont pas proposés."""
        offres = ["Aucun abonnement"] + self.controleur.noms_offres()
        self.listeOffres.config(values=offres)
        # jamais d'offre gardée d'une fois sur l'autre : on ne doit pas abonner un client sans son choix
        self.offre.set(offres[0])
        etat = "readonly" if self.controleur.proposer_borne(client) else "disabled"
        self.listePaiement.config(state=etat)
        self.listeOffres.config(state=etat)

    def entrer(self):
        """Demande l'entrée au contrôleur, affiche son message, puis met l'affichage à jour."""
        client = self._clientChoisi()
        if client is None:
            self.afficherMessage("Choisis d'abord un client")
            return
        offre = self.offre.get()
        self.afficherMessage(self.controleur.se_garer_avec_choix(
            client, self.paiement.get(), None if offre == "Aucun abonnement" else offre))
        self.apresAction()
        self._afficherVoitures()