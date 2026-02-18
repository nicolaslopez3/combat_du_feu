import numpy as np
import random as rd
from tkinter import *
from formes import Rect
from pynput import keyboard


def rgb_to_hex(r, g, b):
    return "#"+('{:02X}' * 3).format(r, g, b)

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


# Window and drawing area setup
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


# Forest class to manage the state of the forest and the fire propagation
class Forest:
    def __init__(self, n, fenetre:Fenetre, step_length, dt):

        # General parameters
        self.fenetre = fenetre
        self.size = n
        self.cell_size = self.fenetre.zone_dessin_size / n
        
        self.step_length = step_length
        self.dt = dt
        self.Niter = 0


        # State matrices
        self.H = 0.5*np.ones((self.size, self.size)) # matrice humidité
        self.T = np.zeros((self.size, self.size))  # matrice température
        self.P = np.random.uniform(0, 1, (self.size, self.size))  # matrice densité
        self.A = [[0 for _ in range(self.size)] for _ in range(self.size)]   # matrice altitude
        self.V = [[(0, 0) for _ in range(self.size)] for _ in range(self.size)]   # matrice du vent (vx, vy)
        self.states = {"warming":[(i, j) for i in range(self.size) for j in range(self.size)], "drying":[], "to_burn":[], "burning":[], "burned":[]}
        self.rects = np.empty((n, n), dtype=Rect)

        # Interaction parameters
        self.paused = False
        self.listener = keyboard.Listener(on_press=self.on_button_press)
        self.listener.start()
        self.fenetre.zone_dessin.bind("<Button-1>", self.on_click)
        self.fenetre.zone_dessin.bind("<ButtonRelease-1>", self.on_click_release)
        self.mode = "fire"
    

    # Button press handler
    def on_button_press(self, key):
        try:
            print(f'Key pressed: {key.char}')
            if key.char == 'w':
                self.mode = "water"
            elif key.char == 'f':
                self.mode = "fire"
            elif key.char == 'c':
                self.mode = "cut"
        except AttributeError:
            print(f'Special key pressed: {key}')
            if key == keyboard.Key.space:
                self.pause()


    # Click handlers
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


    # Forest drawing
    def init_forest(self):
        n = self.size
        N = n //2

        for i in range(n):
            for j in range(n):
                pij = self.P[i,j]
                color = rgb_to_hex(int(250 - 200 * pij), int(255 - 90 * pij), int(254 - 200 * pij))
                self.rects[i, j] = self.fenetre.zone_dessin.create_rectangle((self.cell_size * i, self.cell_size * j),
                                                                             (self.cell_size * (i+1), self.cell_size * (j+1)), fill=color)


    # Funcions for visualization of the fire states
    def show_burning(self, i, j):
        color = rgb_to_hex(255, 0, 0)
        self.fenetre.zone_dessin.itemconfig(self.rects[i, j], fill=color)

    def show_burned(self, i, j):
        color = rgb_to_hex(0, 0, 0)
        self.fenetre.zone_dessin.itemconfig(self.rects[i, j], fill=color)
    
    def show_watered(self, i, j):
        color = rgb_to_hex(0, 0, 255)
        self.fenetre.zone_dessin.itemconfig(self.rects[i, j], fill=color)
    

    # Functions to modify the state of the forest
    def add_water(self, i, j):
        self.H[i,j] = 1
        self.T[i,j] = 0
        self.show_watered(i, j)
    
    def water_ellipse(self, foyer_1, foyer_2, a):
        for i in range(self.size):
            for j in range(self.size):
                if np.sqrt((foyer_1[0] - i)**2 + (foyer_1[1] - j)**2) + np.sqrt((foyer_2[0] - i)**2 + (foyer_2[1] - j)**2) <= a:
                    self.add_water(i, j)
    
    def water_rectangle(self, x1, y1, x2, y2):
        for i in range(min(x1, x2), max(x1, x2)+1):
            for j in range(min(y1, y2), max(y1, y2)+1):
                self.add_water(i, j)
    
    def cut_trees(self, i, j):
        Pext = 0.1
        self.P[i, j] = Pext
        self.show_burned(i, j)
    
    def cut_trees_ellipse(self, foyer_1, foyer_2, a):
        for i in range(self.size):
            for j in range(self.size):
                if np.sqrt((foyer_1[0] - i)**2 + (foyer_1[1] - j)**2) + np.sqrt((foyer_2[0] - i)**2 + (foyer_2[1] - j)**2) <= a:
                    self.cut_trees(i, j)
    
    def cut_trees_rectangle(self, x1, y1, x2, y2):
        for i in range(min(x1, x2), max(x1, x2)+1):
            for j in range(min(y1, y2), max(y1, y2)+1):
                self.cut_trees(i, j)
    
    def add_fire(self, i, j):
        self.T[i, j] = 1
        self.show_burning(i, j)
        self.states["burning"].append((i, j))
        if (i, j) in self.states["warming"]:
            self.states["warming"].remove((i, j))
        if (i, j) in self.states["to_burn"]:
            self.states["to_burn"].remove((i, j))
        if (i, j) in self.states["drying"]:
            self.states["drying"].remove((i, j))
        if (i, j) in self.states["burned"]:
            self.states["burned"].remove((i, j))
    
    def fire_ellipse(self, foyer_1, foyer_2, a):
        for i in range(self.size):
            for j in range(self.size):
                if np.sqrt((foyer_1[0] - i)**2 + (foyer_1[1] - j)**2) + np.sqrt((foyer_2[0] - i)**2 + (foyer_2[1] - j)**2) <= a:
                    self.add_fire(i, j)
    
    def fire_rectangle(self, x1, y1, x2, y2):
        for i in range(min(x1, x2), max(x1, x2)+1):
            for j in range(min(y1, y2), max(y1, y2)+1):
                self.add_fire(i, j)


    # Function to pause and resume the fire propagation
    def pause(self):
        if self.paused:
            self.Niter = self.Niter_mem
            self.paused = False
            self.prop_diff_finies()
        else:
            self.Niter_mem = self.Niter
            self.Niter = -1
            self.paused = True

    # Annexes functions for propagation
    def xhi(self, r):
        pass

    def Mf(self):
        pass

    # Main function for the fire propagation using finite difference method
    def propagation(self, Niter):
        self.Niter = Niter
        self.prop_diff_finies()

    def prop_diff_finies(self):

        dP, dT, dH = np.zeros((self.size, self.size)), np.zeros((self.size, self.size)), np.zeros((self.size, self.size))

        for i in range(self.size):
            for j in range(self.size):
                M = 0

                # Traitement des equations du modele pour chaque point
                if (i, j) in self.states["burning"]:
                    dT[i, j] = 0
                    dP[i, j] = - vr * self.dt * self.P[i, j]
                elif (i, j) in self.states["burned"]:
                    dT[i, j] = -self.T[i, j]
                    dP[i, j] = Pext-self.P[i, j]
                else:
                    # calcul du terme de convolution
                    for burning in self.states["burning"]:
                        ib, jb = burning
                        r = (((i-ib)*self.step_length)**2+((j-jb)*self.step_length)**2)**(1/2)
                        M+=Tf**4/np.pi*a**2/r*np.exp(-A*r)

                    # cas différenciés pour la végétation saine
                    if (i, j) in self.states["warming"]:
                        dT[i, j] = ((M - h * self.T[i, j]) * self.dt) / (self.P[i, j] * (1 + self.H[i, j] * Cw))
                    elif (i, j) in self.states["drying"]:
                        dH[i, j] = ((M-h*self.H[i, j])*self.dt)/(-self.P[i,j]*Lev)
                    elif (i, j) in self.states["to_burn"]:
                        dT[i, j] = ((M - h * self.T[i, j]) * self.dt) / self.P[i, j]

        self.P += dP
        self.T += dT
        self.H += dH

        for i in range(self.size):
            for j in range(self.size):
                if (i, j) in self.states["warming"] and self.T[i, j] >= Tev:
                    self.states["drying"].append((i, j))
                    self.states["warming"].remove((i, j))
                elif (i, j) in self.states["drying"] and self.H[i, j]<=0:
                    self.states["to_burn"].append((i, j))
                    self.states["drying"].remove((i, j))
                elif (i, j) in self.states["to_burn"] and self.T[i, j]>=Tcomb:
                    self.states["burning"].append((i, j))
                    self.states["to_burn"].remove((i, j))
                    self.show_burning(i, j)
                elif (i, j) in self.states["burning"] and self.P[i, j]<=Pext:
                    self.states["burned"].append((i, j))
                    self.states["burning"].remove((i, j))
                    self.show_burned(i, j)

        #print(f"T:{self.T}\n P:{self.P} \n H:{self.H} \n states {self.states}")
        if self.Niter >= 0:
            self.fenetre.after(1000, self.prop_diff_finies)
            self.Niter-=1

        self.fenetre.zone_dessin.update()


if __name__ == "__main__":
    fenetre = Fenetre()
    size_forest = 50
    step_length = 1
    dt = 1
    forest = Forest(size_forest, fenetre, step_length, dt)
    forest.init_forest()
    N_step = 30000
    forest.propagation(N_step)
    fenetre.mainloop()
