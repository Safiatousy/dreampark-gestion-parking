"""Écran « Reprendre la voiture » : on choisit un client et on lui rend sa voiture.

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


class EcranReprendre(tk.Frame):
    """Choix du client, état de ses voitures, immatriculation facultative, bouton Sortir."""

    def __init__(self, parent, controleur, clients, afficherMessage, apresAction):
        """Construit l'écran et ses zones."""
        super().__init__(parent, bg=FOND_PAGE)
        self.controleur = controleur
        self.clients = clients
        self.afficherMessage = afficherMessage
        self.apresAction = apresAction              # appelée après une sortie : met à jour le panneau
        self.parLibelle = {}                        # "Nom (n°1)" -> client

        carte = tk.Frame(self, bg=BLANC, highlightthickness=1, highlightbackground=BORD, highlightcolor=BORD, padx=16, pady=8)
        carte.pack(fill="both", expand=True)
        tk.Label(carte, text="Rendre une voiture à son client", bg=BLANC, fg=TEXTE,
                 font=("Arial", 13, "bold")).pack(anchor="w", pady=(0, 10))
        tk.Label(carte, text="Client", bg=BLANC, fg=TEXTE_DOUX, font=("Arial", 10, "bold")).pack(anchor="w")
        self.choix = tk.StringVar()
        self.liste = ttk.Combobox(carte, textvariable=self.choix, state="readonly", font=("Arial", 11))
        self.liste.pack(fill="x", pady=(2, 12), ipady=3)
        self.liste.bind("<<ComboboxSelected>>", lambda evenement: self._afficherVoitures())

        colonnes = ("immatriculation", "hauteur", "longueur", "etat")
        self.tableau = ttk.Treeview(carte, columns=colonnes, show="headings", height=2)
        for colonne, titre, largeur in zip(colonnes, ("Immatriculation", "Hauteur (m)", "Longueur (m)", "État"),
                                           (150, 100, 100, 150)):
            self.tableau.heading(colonne, text=titre)
            self.tableau.column(colonne, width=largeur, anchor="w")

        consigne = tk.Label(carte, text="Immatriculation de la voiture à reprendre (vide : la première voiture "
                                        "garée du client)", bg=BLANC, fg=TEXTE_DOUX, font=("Arial", 10, "bold"))
        self.immatriculation = tk.StringVar()
        saisie = tk.Entry(carte, textvariable=self.immatriculation, font=("Arial", 11), relief="flat",
                          highlightthickness=1, highlightbackground="#9aa7b4", highlightcolor=VERT)
        bouton = BoutonColore(carte, "Sortir du parking", self.sortir, VERT, "#ffffff", VERT_SURVOL,
                              font=("Arial", 12, "bold"), padx=20, pady=6)
        # le bas est placé en premier (side="bottom") : si la hauteur manque, c'est le tableau qui rétrécit
        bouton.pack(side="bottom", anchor="w")
        saisie.pack(side="bottom", fill="x", pady=(2, 8), ipady=4)
        consigne.pack(side="bottom", anchor="w", pady=(8, 0))
        self.tableau.pack(fill="both", expand=True)
        self.rafraichir()

    def rafraichir(self):
        """Relit la liste des clients et le tableau des voitures."""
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

    def sortir(self):
        """Demande la sortie au contrôleur, affiche son message, puis met l'affichage à jour."""
        client = self._clientChoisi()
        if client is None:
            self.afficherMessage("Choisis d'abord un client")
            return
        # une zone vide veut dire « pas de précision » : on envoie None, comme le prévoit le modèle
        plaque = self.immatriculation.get().strip().upper() or None
        self.afficherMessage(self.controleur.reprendre_voiture(client, plaque))
        self.immatriculation.set("")
        self.apresAction()
        self._afficherVoitures()