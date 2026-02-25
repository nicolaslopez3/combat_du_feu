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

        # Buttons
        self.button_change_mode = Button(text="Change mode", command=self.change_mode)
        self.button_change_mode.pack(side=BOTTOM)
        self.visualisation_mode = "forest"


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

    def change_mode(self):
        if self.visualisation_mode == "forest":
            for (i, j) in self.states["warming"]:
                self.show_warming(i, j)
            for (i, j) in self.states["drying"]:
                self.show_drying(i, j)
            for (i, j) in self.states["to_burn"]:
                self.show_to_burn(i, j)
            for (i, j) in self.states["burning"]:
                self.show_burning(i, j)
            for (i, j) in self.states["burned"]:
                self.show_burned(i, j)
            self.fenetre.update()
            self.visualisation_mode = "states"
        elif self.visualisation_mode == "states":
            for (i, j) in self.states["warming"]:
                pij = self.P[i, j]
                color = rgb_to_hex(int(250 - 200 * pij), int(255 - 90 * pij), int(254 - 200 * pij))
                self.fenetre.zone_dessin.itemconfig(self.rects[i, j], fill=color, outline=color)
            for (i, j) in self.states["drying"]:
                pij = self.P[i, j]
                color = rgb_to_hex(int(250 - 200 * pij), int(255 - 90 * pij), int(254 - 200 * pij))
                self.fenetre.zone_dessin.itemconfig(self.rects[i, j], fill=color, outline=color)
            for (i, j) in self.states["to_burn"]:
                pij = self.P[i, j]
                color = rgb_to_hex(int(250 - 200 * pij), int(255 - 90 * pij), int(254 - 200 * pij))
                self.fenetre.zone_dessin.itemconfig(self.rects[i, j], fill=color, outline=color)
            for (i, j) in self.states["burning"]:
                self.show_burning(i, j)
            for (i, j) in self.states["burned"]:
                self.show_burned(i, j)
            self.fenetre.update()
            self.visualisation_mode = "forest"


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
        for i in range(n):
            for j in range(n):
                pij = self.P[i,j]
                color = rgb_to_hex(int(250 - 200 * pij), int(255 - 90 * pij), int(254 - 200 * pij))
                self.rects[i, j] = self.fenetre.zone_dessin.create_rectangle((self.cell_size * i, self.cell_size * j),
                                                                             (self.cell_size * (i+1), self.cell_size * (j+1)), fill=color, outline=color)


    # Funcions for visualization of the fire states
    def show_warming(self, i, j):
        color = rgb_to_hex(0, 255, 255)
        self.fenetre.zone_dessin.itemconfig(self.rects[i, j], fill=color, outline=color)

    def show_drying(self, i, j):
        color = rgb_to_hex(0, 255, 0)
        self.fenetre.zone_dessin.itemconfig(self.rects[i, j], fill=color, outline=color)

    def show_to_burn(self, i, j):
        color = rgb_to_hex(255, 255, 0)
        self.fenetre.zone_dessin.itemconfig(self.rects[i, j], fill=color, outline=color)

    def show_burning(self, i, j):
        color = rgb_to_hex(255, 0, 0)
        self.fenetre.zone_dessin.itemconfig(self.rects[i, j], fill=color, outline=color)

    def show_burned(self, i, j):
        color = rgb_to_hex(0, 0, 0)
        self.fenetre.zone_dessin.itemconfig(self.rects[i, j], fill=color, outline=color)
    
    def show_watered(self, i, j):
        color = rgb_to_hex(0, 0, 255)
        self.fenetre.zone_dessin.itemconfig(self.rects[i, j], fill=color, outline=color)
    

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
    def xhi(self, r, alphaf, phi, phif):
        return a**2/r*np.exp(-A*r*(1+np.sin(alphaf)**2*(1-np.sin(alphaf)*np.cos(phi-phif)))/np.cos(alphaf))

    def calc_M(self, size):
        c = size//2
        M = np.zeros((size, size))
        for i in range(size):
            for j in range(size):
                if i!=c or j!=c:
                    r = np.sqrt((i-c)**2+(j-c)**2)
                    M[i, j] = Tf**4/np.pi*self.xhi(r, 0, 0, 0)
        return M

    def apply_M(self, M, ib, jb):
        size = np.shape(M)[0]
        radius = size//2

        for i in range(size):
            for j in range(size):
                x, y = ib+(i-radius), jb+(j-radius)
                if (x, y) in self.states["warming"]:
                    self.T[x, y] += ((M[i, j] - h * self.T[x, y]) * self.dt) / (self.P[x, y] * (1 + self.H[x, y] * Cw))
                elif (x, y) in self.states["drying"]:
                    self.H[x, y] = ((M[i, j]-h*self.H[x, y])*self.dt)/(-self.P[x,y]*Lev)
                elif (x, y) in self.states["to_burn"]:
                    self.T[x, y] = ((M[i, j] - h * self.T[x, y]) * self.dt) / self.P[x, y]

    # to update the state of each cell (warming => drying => to burn => burning => burned)
    def update_states(self):
        mask_is_burning = (self.T > 1.0)
        mask_is_burned = (self.P <= Pext)
        mask_is_drying = (self.T >= Tev) & (self.H > 0)
        mask_is_to_burn = (self.H <= 0) & (self.T < Tcomb)
        for i in range(self.size):
            for j in range(self.size):
                if (i, j) in self.states["warming"] and self.T[i, j] >= Tev:
                    self.states["drying"].append((i, j))
                    self.states["warming"].remove((i, j))
                    if self.visualisation_mode == "states":
                        self.show_drying(i, j)
                elif (i, j) in self.states["drying"] and self.H[i, j]<=0:
                    self.states["to_burn"].append((i, j))
                    self.states["drying"].remove((i, j))
                    if self.visualisation_mode == "states":
                        self.show_to_burn(i, j)
                elif (i, j) in self.states["to_burn"] and self.T[i, j]>=Tcomb:
                    self.states["burning"].append((i, j))
                    self.states["to_burn"].remove((i, j))
                    self.show_burning(i, j)
                elif (i, j) in self.states["burning"] and self.P[i, j]<=Pext:
                    self.states["burned"].append((i, j))
                    self.states["burning"].remove((i, j))
                    self.show_burned(i, j)
        self.fenetre.update()

    # Main function for the fire propagation using finite difference method
    def propagation(self, Niter):
        self.Niter = Niter
        self.prop_diff_finies3()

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

        self.update_states()

        if self.Niter >= 0:
            self.fenetre.after(10, self.prop_diff_finies)
            self.Niter-=1

    def prop_diff_finies2(self):    # rayon de la zone d'influence du feu
        radius = 2
        size = 2*radius+1

        M = self.calc_M(size)
        for (ib, jb) in self.states["burning"]:

            self.apply_M(M, ib, jb)
            self.T[ib, jb] = 1
            self.P[ib, jb] -= vr * self.dt * self.P[ib, jb]

        for (ib_, jb_) in self.states["burned"]:
            self.T[ib_, jb_] -= self.T[ib_, jb_]
            self.P[ib_, jb_] = Pext

        self.update_states()

        if self.Niter >= 0:
            self.fenetre.after(10, self.prop_diff_finies2)
            self.Niter-=1

    def update_visuals(self, burning_mask):
        burning_coords = np.argwhere(burning_mask)
        for i, j in burning_coords:
            self.fenetre.zone_dessin.itemconfig(self.rects[i, j], fill="red", outline="red")

        burned_mask = (self.P <= Pext)
        burned_coords = np.argwhere(burned_mask)
        for i, j in burned_coords:
            self.fenetre.zone_dessin.itemconfig(self.rects[i, j], fill="black", outline = "black")

        self.fenetre.update_idletasks()

    def prop_diff_finies3(self):
        from scipy.signal import convolve2d

        burning_mask = (self.T >= Tcomb) & (self.P > Pext)

        # Noyau de propagation (la chaleur se diffuse aux voisins immédiats)
        kernel = np.array([[0, 0.2, 0],
                           [0.2, 0.0, 0.2],
                           [0, 0.2, 1]])

        M = convolve2d(burning_mask.astype(float), kernel, mode='same') * Tf ** 4 * a ** 2

        warming_mask = (self.H > 0) & (self.T < Tev)
        drying_mask = (self.H > 0) & (self.T >= Tev)
        to_burn_mask = (self.H <= 0) & (self.T < Tcomb) & (self.P > Pext)

        self.T[warming_mask] += ((M[warming_mask] - h * self.T[warming_mask]) * self.dt) / (
                    self.P[warming_mask] * (1 + self.H[warming_mask] * Cw))
        self.H[drying_mask] -= ((M[drying_mask] - h * self.H[drying_mask]) * self.dt) / (self.P[drying_mask] * Lev)
        self.T[to_burn_mask] += ((M[to_burn_mask] - h * self.T[to_burn_mask]) * self.dt) / self.P[to_burn_mask]
        self.P[burning_mask] -= vr * self.dt * self.P[burning_mask]

        self.update_visuals(burning_mask)

        if self.Niter > 0 and not self.paused:
            self.Niter -= 1
            self.fenetre.after(10, self.prop_diff_finies3)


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
