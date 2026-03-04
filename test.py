import numpy as np
import random as rd
from tkinter import *
from scipy.signal import convolve2d
from pynput import keyboard


def rgb_to_hex(r, g, b):
    # Sécurisation des valeurs RGB entre 0 et 255
    r, g, b = max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b))
    return "#" + ('{:02X}' * 3).format(r, g, b)


# Paramètres du modèle de propagation
h = 0.28
Cw = 1.74
Tev = 0.24
Tcomb = 1
Lev = 3.12
Pext = 0.1
vr = 0.79
a = 0.2
A = 20
Tf = 1200


class Fenetre(Tk):
    def __init__(self):
        Tk.__init__(self)
        self.geometry('800x650+200+10')
        self.title("Modèle de Feu de Forêt - Différences Finies")
        self.zone_dessin_size = 600
        self.zone_dessin = ZoneAffichage(self, self.zone_dessin_size, self.zone_dessin_size)
        self.zone_dessin.pack(side=TOP)


class ZoneAffichage(Canvas):
    def __init__(self, parent, largeur, hauteur):
        Canvas.__init__(self, parent, width=largeur, height=hauteur, bg="white")


class Forest:
    def __init__(self, n, fenetre: Fenetre, step_length, dt):
        self.fenetre = fenetre
        self.size = n
        self.cell_size = self.fenetre.zone_dessin_size / n
        self.step_length = step_length
        self.dt = dt
        self.Niter = 0

        # Matrices d'états physiques
        self.H = 0.5 * np.ones((self.size, self.size))  # Humidité
        self.T = np.zeros((self.size, self.size))  # Température
        self.P = np.random.uniform(0.5, 1, (self.size, self.size))  # Densité combustible

        # Pour stocker les IDs des rectangles Tkinter
        self.rects = np.empty((n, n), dtype=int)

        # État visuel précédent (pour optimiser l'affichage Tkinter)
        self.display_state = np.full((n, n), -1)

        # Création du noyau de convolution thermique
        self.setup_heat_kernel(radius=3)  # Rayon d'influence ajustable

        # Interactions
        self.paused = False
        self.listener = keyboard.Listener(on_press=self.on_button_press)
        self.listener.start()
        self.fenetre.zone_dessin.bind("<Button-1>", self.on_click)
        self.fenetre.zone_dessin.bind("<ButtonRelease-1>", self.on_click_release)
        self.mode = "fire"

        self.button_change_mode = Button(text="Pause / Reprendre", command=self.pause)
        self.button_change_mode.pack(side=BOTTOM, pady=10)

    def setup_heat_kernel(self, radius=5):
        """Crée le noyau de convolution pour le flux thermique radiatif."""
        size = 2 * radius + 1
        kernel = np.zeros((size, size))
        center = radius

        for i in range(size):
            for j in range(size):
                if i == center and j == center:
                    continue
                r = np.sqrt(((i - center) * self.step_length) ** 2 +
                            ((j - center) * self.step_length) ** 2)
                if r > 0:
                    kernel[i, j] = (Tf ** 4 / np.pi) * (a ** 2 / r) * np.exp(-A * r)

        self.heat_kernel = kernel

    # Gestion des touches clavier
    def on_button_press(self, key):
        try:
            if key.char == 'w':
                self.mode = "water"
            elif key.char == 'f':
                self.mode = "fire"
            elif key.char == 'c':
                self.mode = "cut"
        except AttributeError:
            if key == keyboard.Key.space:
                self.pause()

    # Gestion des clics souris
    def on_click(self, event):
        self.i = max(0, min(self.size - 1, int(event.x // self.cell_size)))
        self.j = max(0, min(self.size - 1, int(event.y // self.cell_size)))

    def on_click_release(self, event):
        i_release = max(0, min(self.size - 1, int(event.x // self.cell_size)))
        j_release = max(0, min(self.size - 1, int(event.y // self.cell_size)))

        if self.mode == "water":
            self.water_rectangle(self.i, self.j, i_release, j_release)
        elif self.mode == "fire":
            self.fire_rectangle(self.i, self.j, i_release, j_release)
        elif self.mode == "cut":
            self.cut_trees_rectangle(self.i, self.j, i_release, j_release)

    # --- Initialisation de la forêt ---
    def init_forest(self):
        for i in range(self.size):
            for j in range(self.size):
                pij = self.P[i, j]
                color = rgb_to_hex(int(250 - 200 * pij), int(255 - 90 * pij), int(254 - 200 * pij))
                self.rects[i, j] = self.fenetre.zone_dessin.create_rectangle(
                    self.cell_size * i, self.cell_size * j,
                    self.cell_size * (i + 1), self.cell_size * (j + 1),
                    fill=color, outline=color)

    # --- Interactions utilisateur sur la matrice ---
    def water_rectangle(self, x1, y1, x2, y2):
        x_min, x_max = min(x1, x2), max(x1, x2)
        y_min, y_max = min(y1, y2), max(y1, y2)
        self.H[x_min:x_max + 1, y_min:y_max + 1] = 1.0
        self.T[x_min:x_max + 1, y_min:y_max + 1] = 0.0

    def cut_trees_rectangle(self, x1, y1, x2, y2):
        x_min, x_max = min(x1, x2), max(x1, x2)
        y_min, y_max = min(y1, y2), max(y1, y2)
        self.P[x_min:x_max + 1, y_min:y_max + 1] = Pext

    def fire_rectangle(self, x1, y1, x2, y2):
        x_min, x_max = min(x1, x2), max(x1, x2)
        y_min, y_max = min(y1, y2), max(y1, y2)
        self.T[x_min:x_max + 1, y_min:y_max + 1] = Tcomb + 0.1

    def pause(self):
        if self.paused:
            self.paused = False
            self.prop_diff_finies()
        else:
            self.paused = True

    # --- Cœur de l'algorithme (Optimisé avec Numpy et Convolve2D) ---
    def propagation(self, Niter):
        self.Niter = Niter
        self.prop_diff_finies()

    def prop_diff_finies(self):
        if self.paused:
            return

        # 1. Évaluation des états grâce à des masques booléens
        burned_mask = (self.P <= Pext)
        burning_mask = (self.T >= Tcomb) & (self.P > Pext)
        to_burn_mask = (self.H <= 0) & (self.T < Tcomb) & (self.P > Pext)
        drying_mask = (self.H > 0) & (self.T >= Tev) & (self.P > Pext)
        warming_mask = (self.H > 0) & (self.T < Tev) & (self.P > Pext)

        # 2. Calcul du rayonnement thermique avec la convolution
        # Remplace toutes les boucles for imbriquées !
        M = convolve2d(burning_mask.astype(float), self.heat_kernel, mode='same', boundary='fill', fillvalue=0)

        # 3. Mise à jour vectorisée des grandeurs physiques
        # Végétation qui chauffe
        self.T[warming_mask] += ((M[warming_mask] - h * self.T[warming_mask]) * self.dt) / (
                    self.P[warming_mask] * (1 + self.H[warming_mask] * Cw))

        # Végétation qui sèche (l'humidité baisse)
        self.H[drying_mask] += ((M[drying_mask] - h * self.H[drying_mask]) * self.dt) / (-self.P[drying_mask] * Lev)

        # Végétation prête à brûler
        self.T[to_burn_mask] += ((M[to_burn_mask] - h * self.T[to_burn_mask]) * self.dt) / self.P[to_burn_mask]

        # Végétation en feu (consommation du combustible)
        self.P[burning_mask] -= vr * self.dt * self.P[burning_mask]

        # Maintien de l'extinction
        self.T[burned_mask] = 0

        # 4. Mise à jour graphique
        self.update_visuals(warming_mask, drying_mask, to_burn_mask, burning_mask, burned_mask)

        # 5. Boucle temporelle
        if self.Niter > 0:
            self.Niter -= 1
            self.fenetre.after(30, self.prop_diff_finies)

    def update_visuals(self, warming, drying, to_burn, burning, burned):
        """Met à jour l'interface Tkinter uniquement là où l'état a changé."""
        # Création d'une matrice des états actuels
        new_state = np.zeros((self.size, self.size), dtype=int)
        new_state[warming] = 0
        new_state[drying] = 1
        new_state[to_burn] = 2
        new_state[burning] = 3
        new_state[burned] = 4

        # Identifier les pixels qui ont changé depuis le frame précédent
        changed = (new_state != self.display_state)
        y_coords, x_coords = np.where(changed)

        # Couleurs associées aux états
        # 0: base, 1: séchage (vert clair), 2: prêt à brûler (jaune), 3: en feu (rouge), 4: brûlé (noir)
        couleurs = {
            1: "#00FF00",
            2: "#FFFF00",
            3: "#FF0000",
            4: "#000000"
        }

        for y, x in zip(y_coords, x_coords):
            etat = new_state[y, x]
            if etat == 0:
                # Retour à la couleur de base liée à la densité
                pij = self.P[y, x]
                color = rgb_to_hex(int(250 - 200 * pij), int(255 - 90 * pij), int(254 - 200 * pij))
            else:
                color = couleurs[etat]

            self.fenetre.zone_dessin.itemconfig(self.rects[y, x], fill=color, outline=color)

        self.display_state = new_state.copy()


if __name__ == "__main__":
    fenetre = Fenetre()

    size_forest = 50
    step_length = 1.0
    dt = 0.5

    forest = Forest(size_forest, fenetre, step_length, dt)
    forest.init_forest()

    # Allumage initial pour voir la propagation immédiatement
    forest.fire_rectangle(24, 24, 26, 26)

    N_step = 30000
    forest.propagation(N_step)

    fenetre.mainloop()