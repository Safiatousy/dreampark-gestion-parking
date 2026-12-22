"""Fenêtre principale de DreamPark : accueil, menu de gauche et écrans.

Auteur : Safiatou Sy
"""
import tkinter as tk
from tkinter import messagebox

from view.ecran_accueil import EcranAccueil
from view.ecran_clients import EcranClients
from view.ecran_garer import EcranGarer
from view.ecran_reprendre import EcranReprendre
from view.ecran_services import EcranServices
from view.ecran_statistiques import EcranStatistiques
from view.ecran_tableau_bord import EcranTableauBord
from view.widgets import BoutonColore

MENU = "#12263a"
MENU_ACTIF = "#0f766e"
MENU_SURVOL = "#1d3b57"
FOND_PAGE = "#f2f5f8"
TEXTE = "#1b2733"
TEXTE_DOUX = "#3d4a57"
FOND_MESSAGE = "#dde6ef"
# couleurs de la zone de messages : (fond, texte) selon le niveau donné par le contrôleur
COULEURS_MESSAGE = {
    "neutre": (FOND_MESSAGE, TEXTE),
    "succes": ("#dcfce7", "#166534"),       # vert : l'action a réussi
    "attention": ("#ffedd5", "#9a3412"),    # orange : information ou précaution
    "erreur": ("#fde2e2", "#9b1c1c"),       # rouge : refus ou erreur
}
PAGES = ["Tableau de bord", "Clients", "Se garer", "Reprendre la voiture", "Services", "Statistiques"]


class FenetrePrincipale(tk.Tk):
    """La fenêtre : deux grands blocs superposés (accueil, application), un seul visible à la fois."""

    def __init__(self, controleur, clients):
        """Crée la fenêtre, l'accueil et l'application, et montre l'accueil."""
        super().__init__()
        self.title("DreamPark : gestion du parking")
        self.geometry("1100x700")
        self.minsize(900, 600)
        self.controleur = controleur
        self.clients = clients          # la même liste que celle des statistiques
        self.pages = {}                 # nom d'écran -> Frame
        self.boutonsMenu = {}           # nom d'écran -> bouton du menu
        self.pageOuverte = PAGES[0]

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.accueil = EcranAccueil(self, controleur, self.afficherApplication)
        self.application = tk.Frame(self, bg=FOND_PAGE)
        self._construireApplication()
        # même case de la grille : le dernier appel à tkraise() montre l'un ou l'autre
        for bloc in (self.application, self.accueil):
            bloc.grid(row=0, column=0, sticky="nsew")
        self.accueil.tkraise()
        # fermer la fenêtre (croix, ou Cmd+Q sur Mac) passe par quitter()
        self.protocol("WM_DELETE_WINDOW", self.quitter)
        if self.tk.call("tk", "windowingsystem") == "aqua":
            self.createcommand("tk::mac::Quit", self.quitter)

    def _construireApplication(self):
        """Menu de gauche, en-tête, zone des écrans et zone de messages."""
        appli = self.application
        appli.grid_rowconfigure(0, weight=1)
        appli.grid_columnconfigure(1, weight=1)

        menu = tk.Frame(appli, bg=MENU, width=230)
        menu.grid(row=0, column=0, sticky="ns")
        menu.grid_propagate(False)
        tk.Label(menu, text="DreamPark", bg=MENU, fg="#ffffff",
                 font=("Arial", 20, "bold")).pack(anchor="w", padx=18, pady=(22, 20))
        for nom in PAGES:
            bouton = BoutonColore(menu, nom, lambda n=nom: self.afficherPage(n), MENU, "#ffffff",
                                  MENU_SURVOL, font=("Arial", 12), anchor="w", padx=16, pady=10)
            bouton.pack(fill="x", padx=10, pady=2)
            self.boutonsMenu[nom] = bouton
        for texte, commande in (("Charger", self.charger), ("Enregistrer", self.enregistrer)):
            BoutonColore(menu, texte, commande, MENU, "#ffffff", MENU_SURVOL, font=("Arial", 11), pady=8,
                         highlightthickness=1, highlightbackground="#5d7389").pack(side="bottom", fill="x",
                                                                                   padx=10, pady=4)

        droite = tk.Frame(appli, bg=FOND_PAGE)
        droite.grid(row=0, column=1, sticky="nsew", padx=24, pady=18)
        droite.grid_rowconfigure(1, weight=1)
        droite.grid_columnconfigure(0, weight=1)

        entete = tk.Frame(droite, bg=FOND_PAGE)
        entete.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        self.titre = tk.Label(entete, bg=FOND_PAGE, fg=TEXTE, font=("Arial", 22, "bold"))
        self.titre.pack(side="left")
        self.panneauEntete = tk.Label(entete, bg="#0f766e", fg="#ffffff", padx=14, pady=6,
                                      font=("Arial", 11, "bold"))
        self.panneauEntete.pack(side="right")

        # une page par écran, toutes dans la même case : celle qu'on remonte avec tkraise() est visible
        zone = tk.Frame(droite, bg=FOND_PAGE)
        zone.grid(row=1, column=0, sticky="nsew")
        zone.grid_rowconfigure(0, weight=1)
        zone.grid_columnconfigure(0, weight=1)
        for nom in PAGES:
            self.pages[nom] = self._creerPage(zone, nom)

        # un bandeau uni, sans bordure : sur Mac, la bordure d'un Label se dessinait mal
        self.message = tk.Label(droite, bg=FOND_MESSAGE, fg=TEXTE, anchor="w", justify="left", padx=14, pady=12,
                                wraplength=600, font=("Arial", 13), borderwidth=0, highlightthickness=0)
        self.message.grid(row=2, column=0, sticky="ew", pady=(14, 0))
        # le texte revient à la ligne selon la largeur réelle du bandeau
        self.message.bind("<Configure>", lambda evenement: self.message.config(wraplength=evenement.width - 28))
        self.afficherMessage("Prêt.", "neutre")

    def _creerPage(self, zone, nom):
        """Fabrique l'écran « nom »."""
        if nom == "Tableau de bord":
            page = EcranTableauBord(zone, self.controleur, self.clients)
        elif nom == "Clients":
            page = EcranClients(zone, self.controleur, self.clients, self.afficherMessage)
        elif nom == "Se garer":
            page = EcranGarer(zone, self.controleur, self.clients, self.afficherMessage, self.rafraichirPanneau)
        elif nom == "Reprendre la voiture":
            page = EcranReprendre(zone, self.controleur, self.clients, self.afficherMessage,
                                  self.rafraichirPanneau)
        elif nom == "Services":
            page = EcranServices(zone, self.controleur, self.clients, self.afficherMessage,
                                 self.rafraichirPanneau)
        elif nom == "Statistiques":
            page = EcranStatistiques(zone, self.controleur, self.afficherMessage)
        else:
            page = tk.Frame(zone, bg=FOND_PAGE)
            tk.Label(page, text=f"Écran « {nom} » : à construire", bg=FOND_PAGE, fg=TEXTE_DOUX,
                     font=("Arial", 13)).pack(anchor="nw")
        page.grid(row=0, column=0, sticky="nsew")
        return page

    def afficherApplication(self):
        """Passe de l'accueil à l'application (bouton Entrer)."""
        self.application.tkraise()
        self.afficherPage(PAGES[0])

    def afficherPage(self, nom):
        """Montre l'écran demandé et marque son bouton dans le menu."""
        self.pageOuverte = nom
        ecran = self.pages[nom]
        ecran.tkraise()
        if hasattr(ecran, "rafraichir"):    # les écrans qui affichent l'état du parking se remettent à jour
            ecran.rafraichir()
        self.titre.config(text=nom)
        for autre, bouton in self.boutonsMenu.items():
            bouton.definirFond(MENU_ACTIF if autre == nom else MENU)
        self.rafraichirPanneau()

    def rafraichirPanneau(self):
        """Remet à jour le nombre de places affiché (à appeler après chaque entrée ou sortie)."""
        texte = self.controleur.texte_panneau()
        self.panneauEntete.config(text=texte)
        self.accueil.rafraichir()

    def afficherMessage(self, texte, niveau=None):
        """Affiche un message dans la zone du bas, en rouge (erreur), orange (attention) ou vert (réussite).

        Sans niveau, c'est le contrôleur qui le déduit du texte.
        """
        if niveau is None:
            niveau = self.controleur.niveau_message(texte)
        fond, couleurTexte = COULEURS_MESSAGE[niveau]
        # les lignes sont mises bout à bout : un long message prend moins de hauteur aux écrans
        self.message.config(text="   •   ".join(texte.splitlines()), bg=fond, fg=couleurTexte)

    def enregistrer(self):
        """Bouton Enregistrer : affiche la réponse du contrôleur et rafraîchit l'écran ouvert."""
        self.afficherMessage(self.controleur.enregistrer(self.clients))
        self.afficherPage(self.pageOuverte)

    def charger(self):
        """Bouton Charger : demande confirmation, puis recharge les données."""
        if not messagebox.askyesno("Charger", "Les changements non enregistrés seront perdus. Charger ?",
                                   parent=self):
            return
        self.afficherMessage(self.controleur.charger(self.clients))
        self.afficherPage(self.pageOuverte)

    def quitter(self):
        """Propose d'enregistrer, puis ferme la base et la fenêtre. Annuler laisse la fenêtre ouverte."""
        reponse = messagebox.askyesnocancel("Quitter", "Enregistrer avant de quitter ?", parent=self)
        if reponse is None:
            return
        if reponse:
            message = self.controleur.enregistrer(self.clients)
            if not self.controleur.enregistrementReussi:
                # on reste ouvert pour ne pas perdre les données sans le savoir
                self.afficherMessage(message)
                messagebox.showerror("Quitter", message, parent=self)
                return
        self.controleur.fermer()
        self.destroy()