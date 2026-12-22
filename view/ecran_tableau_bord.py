"""Écran « Tableau de bord » : les chiffres du parking et le plan des places.

Auteur : Safiatou Sy
"""
import tkinter as tk

FOND_PAGE = "#f2f5f8"
BLANC = "#ffffff"
BORD = "#d5dce3"
TEXTE = "#1b2733"
TEXTE_DOUX = "#3d4a57"
OCCUPEE = "#12263a"
LIBRE = "#d6efe9"
LIBRE_BORD = "#6fb3a8"


class EcranTableauBord(tk.Frame):
    """Quatre cartes de chiffres et, dessous, le plan du parking niveau par niveau."""

    def __init__(self, parent, controleur, clients):
        """Construit les quatre cartes et le cadre du plan."""
        super().__init__(parent, bg=FOND_PAGE)
        self.controleur = controleur
        self.clients = clients
        self.valeurs = {}               # nom de la carte -> Label qui affiche le chiffre

        cartes = tk.Frame(self, bg=FOND_PAGE)
        cartes.pack(fill="x")
        for colonne, nom in enumerate(["Places libres", "Voitures présentes", "Passages enregistrés", "Clients"]):
            cartes.grid_columnconfigure(colonne, weight=1)   # chaque carte garde au moins la largeur de son titre
            carte = tk.Frame(cartes, bg=BLANC, highlightthickness=1, highlightbackground=BORD, highlightcolor=BORD, padx=10, pady=8)
            carte.grid(row=0, column=colonne, sticky="ew", padx=(0 if colonne == 0 else 8, 0))
            tk.Label(carte, text=nom, bg=BLANC, fg=TEXTE_DOUX, font=("Arial", 11, "bold")).pack(anchor="w")
            self.valeurs[nom] = tk.Label(carte, bg=BLANC, fg=TEXTE, font=("Arial", 26, "bold"))
            self.valeurs[nom].pack(anchor="w")

        self.plan = tk.Frame(self, bg=BLANC, highlightthickness=1, highlightbackground=BORD, highlightcolor=BORD, padx=16, pady=14)
        self.plan.pack(fill="both", expand=True, pady=(14, 0))
        self.rafraichir()

    def rafraichir(self):
        """Relit l'état du parking et redessine les chiffres et le plan."""
        resume = self.controleur.resume_parking(self.clients)
        self.valeurs["Places libres"].config(text=f"{resume['libres']} / {resume['total']}")
        self.valeurs["Voitures présentes"].config(text=str(resume["voituresPresentes"]))
        self.valeurs["Passages enregistrés"].config(text=str(resume["passages"]))
        self.valeurs["Clients"].config(text=str(resume["clients"]))
        self._dessinerPlan(resume["niveaux"])

    def _dessinerPlan(self, niveaux):
        """Une ligne par niveau, une case par place. On efface tout et on redessine : le plan est petit."""
        for widget in self.plan.winfo_children():
            widget.destroy()
        # la légende est sur la ligne du titre : cela laisse plus de hauteur aux cases
        entete = tk.Frame(self.plan, bg=BLANC)
        entete.pack(fill="x", pady=(0, 6))
        tk.Label(entete, text="Plan du parking", bg=BLANC, fg=TEXTE, font=("Arial", 15, "bold")).pack(side="left")
        legende = tk.Frame(entete, bg=BLANC)
        legende.pack(side="right")
        for couleur, bord, texte in ((OCCUPEE, OCCUPEE, "occupée"), (LIBRE, LIBRE_BORD, "libre")):
            tk.Label(legende, bg=couleur, width=3, font=("Arial", 13), highlightthickness=1,
                     highlightbackground=bord).pack(side="left")
            tk.Label(legende, text=texte, bg=BLANC, fg=TEXTE_DOUX, font=("Arial", 13)).pack(side="left", padx=(6, 20))
        for niveau, places in niveaux.items():
            ligne = tk.Frame(self.plan, bg=BLANC)
            ligne.pack(fill="x", pady=5)
            libres = sum(1 for idPlace, libre in places if libre)
            ligne.grid_columnconfigure(0, minsize=150)      # même largeur de titre sur toutes les lignes
            accord = "places libres" if libres > 1 else "place libre"     # « 0 place », « 2 places »
            tk.Label(ligne, text=f"Niveau {niveau}\n{libres} {accord}", bg=BLANC, fg=TEXTE, justify="left",
                     anchor="w", font=("Arial", 14, "bold")).grid(row=0, column=0, sticky="w")
            for colonne, (idPlace, libre) in enumerate(places, start=1):
                # weight : les colonnes se partagent toute la largeur ; uniform : elles restent égales
                ligne.grid_columnconfigure(colonne, weight=1, uniform="places")
                tk.Label(ligne, text=idPlace, width=3, pady=16, font=("Arial", 13, "bold"),
                         bg=LIBRE if libre else OCCUPEE, fg=TEXTE if libre else "#ffffff",
                         highlightthickness=1,
                         highlightbackground=LIBRE_BORD if libre else OCCUPEE).grid(
                    row=0, column=colonne, sticky="nsew", padx=2)
