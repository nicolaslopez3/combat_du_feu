import numpy as np
import random as rd
from tkinter import *
from scipy.signal import convolve2d


def rgb_to_hex(r, g, b):
    return "#" + ('{:02X}' * 3).format(r, g, b)


def fonction(x):
    p = 0.15
    if x <= -p:
        return 0
    elif x >= p:
        return 1
    else:
        return 1 / 2 + x / (2 * p)


# Parameters for the fire propagation model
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

class Rect:
    """Classe utilitaire pour l'affichage Tkinter"""

    def __init__(self, canvas, x, y, size, color):
        self.id = canvas.create_rectangle(x, y, x + size, y + size, fill=color, outline="")

class Fenetre(Tk):
    def __init__(self):
        Tk.__init__(self)
        self.geometry('800x650+200+10')
        self.zone_dessin_size = 600
        self.zone_dessin = ZoneAffichage(self, self.zone_dessin_size, self.zone_dessin_size)
        self.zone_dessin.pack(side=TOP)


class ZoneAffichage(Canvas):
    def __init__(self, parent, largeur, hauteur):
        Canvas.__init__(self, parent, width=largeur, height=hauteur)


class Forest:
    def __init__(self, n, fenetre: Fenetre, step_length, dt):
        self.step_length = step_length
        self.fenetre = fenetre
        self.size = n
        self.cell_size = self.fenetre.zone_dessin_size / n
        self.H = 0.5 * np.ones((self.size, self.size))  # matrice humidité
        self.T = np.zeros((self.size, self.size))  # matrice température
        self.P = np.random.random((self.size, self.size))  # matrice densité
        self.A = [[0 for _ in range(self.size)] for _ in range(self.size)]  # matrice altitude
        self.V = [[(0, 0) for _ in range(self.size)] for _ in range(self.size)]  # matrice du vent (vx, vy)
        #self.states = {"warming": [(i, j) for i in range(self.size) for j in range(self.size)], "drying": [], "to_burn": [], "burning": [], "burned": []}
        self.states = self.states = {
            "warming": set([(i, j) for i in range(self.size) for j in range(self.size)]),
            "drying": set(),
            "to_burn": set(),
            "burning": set(),
            "burned": set()
        }
        self.dt = dt

        self.rects = np.empty((n, n), dtype=object)


    def init_forest(self):
        n = self.size
        N = n // 2
        points = [(rd.randint(0, n), rd.randint(0, n), 2 * rd.uniform(0, 1) - 1) for k in range(N)]

        for i in range(n):
            for j in range(n):
                pij = self.P[i, j]
                color = rgb_to_hex(int(250 - 200 * pij), int(255 - 90 * pij), int(254 - 200 * pij))
                rect = Rect(self.fenetre.zone_dessin, self.cell_size * i, self.cell_size * j, self.cell_size, color)
                self.rects[i, j] = rect

    def burning(self, i, j):
        self.fenetre.zone_dessin.itemconfig(self.rects[i, j].id, fill="red")

    def burned(self, i, j):
        self.fenetre.zone_dessin.itemconfig(self.rects[i, j].id, fill="black")

    def add_water(self, i, j):
        self.H[i, j] = 1

    def water_ellipse(self, foyer_1, foyer_2, a):
        for i in range(self.size):
            for j in range(self.size):
                if np.sqrt((foyer_1[0] - i) ** 2 + (foyer_1[1] - j) ** 2) + np.sqrt(
                        (foyer_2[0] - i) ** 2 + (foyer_2[1] - j) ** 2) <= a:
                    self.add_water(i, j)

    def water_rectangle(self, x1, y1, x2, y2):
        for i in range(min(x1, x2), max(x1, x2) + 1):
            for j in range(min(y1, y2), max(y1, y2) + 1):
                self.add_water(i, j)

    def cut_trees(self, i, j):
        Pext = 0.1
        self.P[i, j] = Pext

    def cut_trees_ellipse(self, foyer_1, foyer_2, a):
        for i in range(self.size):
            for j in range(self.size):
                if np.sqrt((foyer_1[0] - i) ** 2 + (foyer_1[1] - j) ** 2) + np.sqrt(
                        (foyer_2[0] - i) ** 2 + (foyer_2[1] - j) ** 2) <= a:
                    self.cut_trees(i, j)

    def cut_trees_rectangle(self, x1, y1, x2, y2):
        for i in range(min(x1, x2), max(x1, x2) + 1):
            for j in range(min(y1, y2), max(y1, y2) + 1):
                self.cut_trees(i, j)

    def add_fire(self, i, j):
        self.T[i, j] = 1
        self.burning(i, j)
        self.states["burning"].add((i, j))
        if (i, j) in self.states["warming"]:
            self.states["warming"].discard((i, j))
        if (i, j) in self.states["to_burn"]:
            self.states["to_burn"].discard((i, j))
        if (i, j) in self.states["drying"]:
            self.states["drying"].discard((i, j))
        if (i, j) in self.states["burned"]:
            self.states["burned"].discard((i, j))

    def fire_ellipse(self, foyer_1, foyer_2, a):
        for i in range(self.size):
            for j in range(self.size):
                if np.sqrt((foyer_1[0] - i) ** 2 + (foyer_1[1] - j) ** 2) + np.sqrt(
                        (foyer_2[0] - i) ** 2 + (foyer_2[1] - j) ** 2) <= a:
                    self.add_fire(i, j)

    def fire_rectangle(self, x1, y1, x2, y2):
        for i in range(min(x1, x2), max(x1, x2) + 1):
            for j in range(min(y1, y2), max(y1, y2) + 1):
                self.add_fire(i, j)

    def propagation(self, Niter):
        self.Niter = Niter
        self.fire_ellipse((self.size // 2, self.size // 2), (self.size // 2, self.size // 2), 4)
        self.prop_diff_finies2()

    def prop_diff_finies(self):

        dP, dT, dH = np.zeros((self.size, self.size)), np.zeros((self.size, self.size)), np.zeros(
            (self.size, self.size))

        for i in range(self.size):
            for j in range(self.size):
                M = 0

                # Traitement des equations du modele pour chaque point
                if (i, j) in self.states["burning"]:
                    dT[i, j] = 0
                    dP[i, j] = - vr * self.dt * self.P[i, j]
                elif (i, j) in self.states["burned"]:
                    dT[i, j] = -self.T[i, j]
                    dP[i, j] = Pext - self.P[i, j]
                else:
                    # calcul du terme de convolution
                    for burning in self.states["burning"]:
                        ib, jb = burning
                        r = (((i - ib) * self.step_length) ** 2 + ((j - jb) * self.step_length) ** 2) ** (1 / 2)
                        M += Tf ** 4 / np.pi * a ** 2 / r * np.exp(-A * r)

                    # cas différenciés pour la végétation saine
                    if (i, j) in self.states["warming"]:
                        dT[i, j] = ((M - h * self.T[i, j]) * self.dt) / (self.P[i, j] * (1 + self.H[i, j] * Cw))
                    elif (i, j) in self.states["drying"]:
                        dH[i, j] = ((M - h * self.H[i, j]) * self.dt) / (-self.P[i, j] * Lev)
                    elif (i, j) in self.states["to_burn"]:
                        dT[i, j] = ((M - h * self.T[i, j]) * self.dt) / self.P[i, j]

        self.P += dP
        self.T += dT
        self.H += dH

        for i in range(self.size):
            for j in range(self.size):
                if (i, j) in self.states["warming"] and self.T[i, j] >= Tev:
                    self.states["drying"].add((i, j))
                    self.states["warming"].discard((i, j))
                elif (i, j) in self.states["drying"] and self.H[i, j] <= 0:
                    self.states["to_burn"].add((i, j))
                    self.states["drying"].discard((i, j))
                elif (i, j) in self.states["to_burn"] and self.T[i, j] >= Tcomb:
                    self.states["burning"].add((i, j))
                    self.states["to_burn"].discard((i, j))
                    self.burning(i, j)
                elif (i, j) in self.states["burning"] and self.P[i, j] <= Pext:
                    self.states["burned"].add((i, j))
                    self.states["burning"].discard((i, j))
                    self.burned(i, j)

        # print(f"T:{self.T}\n P:{self.P} \n H:{self.H} \n states {self.states}")
        if self.Niter >= 0:
            self.fenetre.after(100, self.prop_diff_finies)
            self.Niter -= 1

    def prop_diff_finies2(self):
        # 1. Création du noyau de rayonnement (calculé une seule fois ou ici pour l'exemple)
        # Ce noyau définit comment la chaleur se propage d'une cellule brûlante aux voisines
        r_conv = 5
        y, x = np.ogrid[-r_conv:r_conv + 1, -r_conv:r_conv + 1]
        dist = np.hypot(x * self.step_length, y * self.step_length)

        # Noyau basé sur la formule : Tf**4 / pi * a**2 / r * exp(-A * r)
        with np.errstate(divide='ignore', invalid='ignore'):
            kernel = (Tf ** 4 / np.pi * a ** 2 / dist) * np.exp(-A * dist)
        kernel[r_conv, r_conv] = 0  # Pas d'auto-rayonnement

        # 2. Masques d'état (Plus besoin de sets pour le calcul)
        is_burning = (self.T >= Tcomb) & (self.P > Pext)
        is_warming = (self.T < Tev) & (self.H > 0)
        is_drying = (self.T >= Tev) & (self.H > 0)
        is_to_burn = (self.H <= 0) & (self.T < Tcomb)
        is_burned = (self.P <= Pext)

        # 3. Calcul du rayonnement cumulé (Convolution)
        # On convolue la matrice binaire des feux avec le noyau de chaleur
        Mf = convolve2d(is_burning.astype(float), kernel, mode='same')

        # 4. Mises à jour vectorisées
        # Zone en feu : combustion
        self.P[is_burning] -= vr * self.dt * self.P[is_burning]

        # Zone warming
        self.T[is_warming] += ((Mf[is_warming] - h * self.T[is_warming]) * self.dt) / \
                              (self.P[is_warming] * (1 + self.H[is_warming] * Cw))

        # Zone drying
        self.H[is_drying] += ((Mf[is_drying] - h * self.H[is_drying]) * self.dt) / \
                             (-self.P[is_drying] * Lev)

        # Zone to_burn
        self.T[is_to_burn] += ((Mf[is_to_burn] - h * self.T[is_to_burn]) * self.dt) / \
                              self.P[is_to_burn]

        # Correction des limites
        self.H = np.clip(self.H, 0, 1)
        self.T[is_burned] = 0  # Optionnel : éteindre la chaleur après combustion totale

        # 5. Mise à jour visuelle (optimisée : seulement les nouveaux feux)
        # Il faudrait idéalement comparer avec l'ancien masque pour ne dessiner que le changement
        # Pour l'instant, on garde votre logique de récursion
        if self.Niter >= 0:
            self.fenetre.after(100, self.prop_diff_finies2)
            self.Niter -= 1


if __name__ == "__main__":
    fenetre = Fenetre()
    size_forest = 50
    step_length = 1
    dt = 0.2
    forest = Forest(size_forest, fenetre, step_length, dt)
    forest.init_forest()
    N_step = 100
    forest.propagation(N_step)

    fenetre.mainloop()

