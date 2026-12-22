"""Écran « Services » : maintenance, entretien ou livraison d'une voiture garée.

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


class EcranServices(tk.Frame):
    """Choix du client et de sa voiture garée, du service, puis des détails de la livraison."""

    def __init__(self, parent, controleur, clients, afficherMessage, apresAction):
        """Construit l'écran et ses zones."""
        super().__init__(parent, bg=FOND_PAGE)
        self.controleur = controleur
        self.clients = clients
        self.afficherMessage = afficherMessage
        self.apresAction = apresAction
        self.parLibelle = {}                        # "Nom (n°1)" -> client
        self.champs = {}                            # nom du champ -> StringVar
        self.entreesLivraison = []                  # les zones à griser si le service n'est pas une livraison

        carte = tk.Frame(self, bg=BLANC, highlightthickness=1, highlightbackground=BORD, highlightcolor=BORD, padx=16, pady=8)
        carte.pack(fill="both", expand=True)
        for colonne in range(3):
            carte.grid_columnconfigure(colonne, weight=1, uniform="services")
        tk.Label(carte, text="Demander un service (clients abonnés)", bg=BLANC, fg=TEXTE,
                 font=("Arial", 13, "bold")).grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 4))

        self.listeClients = self._liste(carte, "client", "Client", 1, 0)
        self.listeClients.bind("<<ComboboxSelected>>", lambda evenement: self._majVoitures())
        self.listeVoitures = self._liste(carte, "voiture", "Voiture garée", 1, 1)

        tk.Label(carte, text="Service", bg=BLANC, fg=TEXTE_DOUX, font=("Arial", 10, "bold")).grid(
            row=3, column=0, columnspan=3, sticky="w", pady=(6, 0))
        self.champs["service"] = tk.StringVar(value="maintenance")
        boutons = tk.Frame(carte, bg=BLANC)
        boutons.grid(row=4, column=0, columnspan=3, sticky="w")
        for valeur, texte in (("maintenance", "Maintenance"), ("entretien", "Entretien"),
                              ("livraison", "Livraison")):
            tk.Radiobutton(boutons, text=texte, value=valeur, variable=self.champs["service"], bg=BLANC,
                           font=("Arial", 11), command=self._majChampsLivraison).pack(side="left", padx=(0, 18))

        tk.Label(carte, text="Pour une livraison seulement :", bg=BLANC, fg=TEXTE_DOUX,
                 font=("Arial", 10, "italic")).grid(row=5, column=0, columnspan=3, sticky="w", pady=(6, 0))
        self._champ(carte, "date", "Date (jj/mm/aaaa)", 6, 0)
        self._champ(carte, "heure", "Heure (0 à 23)", 6, 1)
        self._champ(carte, "voiturier", "Voiturier n°", 6, 2)
        self._champ(carte, "adresse", "Adresse de livraison", 8, 0, largeur=3)

        BoutonColore(carte, "Demander le service", self.demander, VERT, "#ffffff", VERT_SURVOL,
                     font=("Arial", 12, "bold"), padx=20, pady=6).grid(row=10, column=0, sticky="w", pady=(8, 0))
        self.rafraichir()

    def _liste(self, parent, cle, titre, ligne, colonne):
        """Un titre et une liste déroulante dont on ne peut que choisir une valeur."""
        tk.Label(parent, text=titre, bg=BLANC, fg=TEXTE_DOUX, font=("Arial", 10, "bold")).grid(
            row=ligne, column=colonne, sticky="w")
        self.champs[cle] = tk.StringVar()
        liste = ttk.Combobox(parent, textvariable=self.champs[cle], width=10, state="readonly", font=("Arial", 11))
        liste.grid(row=ligne + 1, column=colonne, sticky="ew", padx=(0, 12), ipady=3)
        return liste

    def _champ(self, parent, cle, titre, ligne, colonne, largeur=1):
        """Un titre et une zone de saisie, rangés dans la liste des zones de la livraison."""
        tk.Label(parent, text=titre, bg=BLANC, fg=TEXTE_DOUX, font=("Arial", 10, "bold")).grid(
            row=ligne, column=colonne, columnspan=largeur, sticky="w", pady=(4, 0))
        self.champs[cle] = tk.StringVar()
        entree = tk.Entry(parent, textvariable=self.champs[cle], width=10, font=("Arial", 11), relief="flat",
                          highlightthickness=1, highlightbackground="#9aa7b4", highlightcolor=VERT)
        entree.grid(row=ligne + 1, column=colonne, columnspan=largeur, sticky="ew", padx=(0, 12), ipady=3)
        self.entreesLivraison.append(entree)

    def _majChampsLivraison(self):
        """Grise les zones de la livraison quand le service choisi est une maintenance ou un entretien."""
        etat = "normal" if self.champs["service"].get() == "livraison" else "disabled"
        for entree in self.entreesLivraison:
            entree.config(state=etat)

    def rafraichir(self):
        """Relit la liste des clients, puis celle des voitures garées."""
        self.parLibelle = {self.controleur.libelle_client(c): c for c in self.clients}
        self.listeClients.config(values=list(self.parLibelle))
        if self.champs["client"].get() not in self.parLibelle:
            self.champs["client"].set("")
        self._majVoitures()
        self._majChampsLivraison()

    def _majVoitures(self):
        """Remplit la liste des voitures garées du client choisi."""
        client = self.parLibelle.get(self.champs["client"].get())
        plaques = self.controleur.voitures_garees(client) if client is not None else []
        self.listeVoitures.config(values=plaques)
        if self.champs["voiture"].get() not in plaques:
            self.champs["voiture"].set(plaques[0] if plaques else "")

    def demander(self):
        """Envoie la demande au contrôleur et affiche sa réponse."""
        client = self.parLibelle.get(self.champs["client"].get())
        if client is None:
            self.afficherMessage("Choisis d'abord un client")
            return
        if not self.champs["voiture"].get():
            self.afficherMessage("Ce client n'a aucune voiture garée : fais-la d'abord entrer")
            return
        self.afficherMessage(self.controleur.demander_service(
            client, self.champs["service"].get(), self.champs["voiture"].get(),
            self.champs["date"].get(), self.champs["heure"].get(), self.champs["adresse"].get(),
            self.champs["voiturier"].get()))
        self.apresAction()
        self._majVoitures()