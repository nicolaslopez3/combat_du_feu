import numpy as np
import random as rd
import matplotlib.patches as p
from tkinter import *
from formes import Rect
import time
import matplotlib.pyplot as plt
import matplotlib.image as mpimg


def rgb_to_hex(r, g, b):
    return "#"+('{:02X}' * 3).format(r, g, b)


def fonction(x):
    p = 0.15
    if x <= -p:
        return 0
    elif x >= p:
        return 1
    else:
        return 1/2+x/(2*p)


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
    def __init__(self, n, fenetre:Fenetre, step_length):
        self.step_length = step_length
        self.fenetre = fenetre
        self.size = n
        self.cell_size = self.fenetre.zone_dessin_size / n
        self.H = 0.5*np.ones((self.size, self.size)) # matrice humidité
        self.T = np.zeros((self.size, self.size))  # matrice température
        self.P = np.random.random((self.size, self.size))  # matrice densité
        self.A = [[0 for _ in range(self.size)] for _ in range(self.size)]   # matrice altitude
        self.V = [[(0, 0) for _ in range(self.size)] for _ in range(self.size)]   # matrice du vent (vx, vy)

    def init_forest(self):
        n = self.size
        N = n //2
        points = [(rd.randint(0, n), rd.randint(0, n), 2*rd.uniform(0, 1)-1) for k in range(N)]

        for i in range(n):
            for j in range(n):
                pij = self.P[i,j]
                color = rgb_to_hex(int(250 - 200 * pij), int(255 - 90 * pij), int(254 - 200 * pij))
                rect = Rect(self.fenetre.zone_dessin, self.cell_size * i, self.cell_size * j, self.cell_size,
                                 self.cell_size, color)

    def burning(self, i, j):
        color = rgb_to_hex(255, 0, 0)
        rect = Rect(self.fenetre.zone_dessin, self.cell_size * i, self.cell_size * j, self.cell_size,
                    self.cell_size, color)

    def burned(self, i, j):
        color = rgb_to_hex(0, 0, 0)
        rect = Rect(self.fenetre.zone_dessin, self.cell_size * i, self.cell_size * j, self.cell_size,
                    self.cell_size, color)
        
    def add_water(self, coord):
        self.H[coord[0],coord[1]] = 1
    
    def water_ellipse(self, foyer_1, foyer_2, a):
        for i in range(self.size):
            for j in range(self.size):
                if np.sqrt((foyer_1[0] - i)**2 + (foyer_1[1] - j)**2) + np.sqrt((foyer_2[0] - i)**2 + (foyer_2[1] - j)**2) <= a:
                    self.add_water(i, j)
    
    def water_rectangle(self, x1, y1, x2, y2):
        for i in range(min(x1, x2), max(x1, x2)+1):
            for j in range(min(y1, y2), max(y1, y2)+1):
                self.add_water(i, j)
    
    def cut_trees(self, coord):
        Pext = 0.1
        self.P[coord[0],coord[1]] = Pext
    
    def cut_trees_ellipse(self, foyer_1, foyer_2, a):
        for i in range(self.size):
            for j in range(self.size):
                if np.sqrt((foyer_1[0] - i)**2 + (foyer_1[1] - j)**2) + np.sqrt((foyer_2[0] - i)**2 + (foyer_2[1] - j)**2) <= a:
                    self.cut_trees(i, j)
    
    def cut_trees_rectangle(self, x1, y1, x2, y2):
        for i in range(min(x1, x2), max(x1, x2)+1):
            for j in range(min(y1, y2), max(y1, y2)+1):
                self.cut_trees(i, j)
    
    def add_fire(self, coord):
        self.T[coord[0],coord[1]] = 1
    
    def fire_ellipse(self, foyer_1, foyer_2, a):
        for i in range(self.size):
            for j in range(self.size):
                if np.sqrt((foyer_1[0] - i)**2 + (foyer_1[1] - j)**2) + np.sqrt((foyer_2[0] - i)**2 + (foyer_2[1] - j)**2) <= a:
                    self.add_fire(i, j)
    
    def fire_rectangle(self, x1, y1, x2, y2):
        for i in range(min(x1, x2), max(x1, x2)+1):
            for j in range(min(y1, y2), max(y1, y2)+1):
                self.add_fire(i, j)

class Propagation:
    def __init__(self, forest:Forest, Niter):
        self.Niter = Niter
        self.radius = 3
        self.forest = forest
        self.states = {"warming":[(i, j) for i in range(self.forest.size) for j in range(self.forest.size)], "drying":[], "to_burn":[], "burning":[], "burned":[]}

    def start(self, i1, i2, j1, j2):
        for i in range(i1, i2):
            for j in range(j1, j2):
                self.states["burning"].append((i,j))
                self.states["warming"].remove((i, j))
                self.forest.burning(i, j)
                self.forest.T[i, j] = 1

    def check(self, b):
        i, j = b
        ind = True
        for incrx, incry in {(-1, 0), (1, 0), (0, 1), (0, -1)}:
            if not (i+incrx, j+incry) in self.states["burning"]:
                ind = False
        return ind

    def propagate_random(self):
        new_burning = []
        for burning in self.states["burning"]:
            i, j = burning
            for incrx, incry in {(-1, 0), (1, 0), (0, 1), (0, -1)}:
                if not (i+incrx, j+incry) in new_burning+self.states["burning"]:
                    if rd.uniform(0, 1)<self.forest.P[i+incrx][j+incry]/4:
                        new_burning.append((i+incrx, j+incry))
                        self.forest.burning(i+incrx, j+incry)
        self.states["burning"] += new_burning

        for burning in self.states["burning"]:
            if self.check(burning):
                self.states["burning"].remove(burning)

        print(len(self.states["burning"]))
        self.forest.fenetre.after(100, self.propagate_random)

    def prop_diff_finies(self):
        dt = 60
        n = self.forest.size
        P = self.forest.P
        T = self.forest.T
        H = self.forest.H
        dP, dT, dH = np.zeros((n, n)), np.zeros((n, n)), np.zeros((n, n))

        h = 0.28
        Cw = 1.74
        Tev = 0.24
        Tcomb = 1
        Lev = 3.12
        Pext = 0.1
        vr = 0.0079
        a = 0.2
        A = 2
        Tf = 1200

        for i in range(n):
            for j in range(n):
                M = 0

                # Traitement des equations du modele pour chaque point
                if (i, j) in self.states["burning"]:
                    dT[i, j] = 0
                    dP[i, j] = - vr * dt * P[i, j]
                elif (i, j) in self.states["burned"]:
                    dT[i, j] = -T[i, j]
                    dP[i, j] = Pext-P[i, j]
                else:
                    # calcul du terme de convolution
                    for burning in self.states["burning"]:
                        ib, jb = burning
                        r = (((i-ib)*self.forest.step_length)**2+((j-jb)*self.forest.step_length)**2)**(1/2)
                        M+=Tf**4/np.pi*a**2/r*np.exp(-A*r)

                    # cas différenciés pour la végétation saine
                    if (i, j) in self.states["warming"]:
                        dT[i, j] = ((M - h * T[i, j]) * dt) / (P[i, j] * (1 + H[i, j] * Cw))
                    elif (i, j) in self.states["drying"]:
                        dH[i, j] = ((M-h*H[i, j])*dt)/(-P[i,j]*Lev)
                    elif (i, j) in self.states["to_burn"]:
                        dT[i, j] = ((M - h * T[i, j]) * dt) / P[i, j]

        self.forest.P += dP
        self.forest.T += dT
        self.forest.H += dH

        for i in range(n):
            for j in range(n):
                if (i, j) in self.states["warming"] and T[i, j] >= Tev:
                    self.states["drying"].append((i, j))
                    self.states["warming"].remove((i, j))
                elif (i, j) in self.states["drying"] and H[i, j]<=0:
                    self.states["to_burn"].append((i, j))
                    self.states["drying"].remove((i, j))
                elif (i, j) in self.states["to_burn"] and T[i, j]>=Tcomb:
                    self.states["burning"].append((i, j))
                    self.states["to_burn"].remove((i, j))
                    self.forest.burning(i, j)
                elif (i, j) in self.states["burning"] and P[i, j]<=Pext:
                    self.states["burned"].append((i, j))
                    self.states["burning"].remove((i, j))
                    self.forest.burned(i, j)

        #print(f"T:{T}\n P:{P} \n H:{H} \n states {self.states}")
        if self.Niter >= 0:
            self.forest.fenetre.after(100, self.prop_diff_finies)
            self.Niter-=1


if __name__ == "__main__":
    fenetre = Fenetre()
    forest = Forest(50, fenetre, 5)
    forest.init_forest()
    prop = Propagation(forest, 100)
    prop.start(10, 15, 10, 15)
    prop.prop_diff_finies()
    fenetre.mainloop()

