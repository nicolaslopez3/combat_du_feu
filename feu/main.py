import numpy as np
import random as rd
import matplotlib.patches as p
import matplotlib.pyplot as plt
from tkinter import *
from formes import Forme, Rectangle


def rgb_to_hex(r, g, b):
    return "#"+('{:02X}' * 3).format(r, g, b)


class Forest(Tk):
    def __init__(self, size):
        Tk.__init__(self)
        self.size = size
        self.zone_dessin_size = 600
        self.zone_dessin = ZoneAffichage(self, self.zone_dessin_size, self.zone_dessin_size)
        self.zone_dessin.pack(side=TOP)
        self.square_size = self.zone_dessin_size/self.size
        self.geometry('800x650+200+10')
        self.matrix = [[Rectangle(self.zone_dessin, self.square_size*i, self.square_size*j, self.square_size, self.square_size, "white", 0, 0) for i in range(self.size)] for j in range(self.size)]
        self.bind("<Button-1>", self.init_fire)
        self.bind("<Button-3>", self.propagation)
        self.liste_en_feu = []
        self.alti_max = 100

        menubar = Menu(self, tearoff=0)

        # Menu Fichier : New, Quit
        menuFichier = Menu(menubar, tearoff=0)
        menuFichier.add_command(label='New', command=self.askdensity)
        menuFichier.add_separator()
        menuFichier.add_command(label='Quitter', command=self.destroy)
        menubar.add_cascade(label='Fichier', menu=menuFichier)

        menuView = Menu(menubar, tearoff=0)
        menuView.add_command(label='Density', command=self.change_to_density)
        menuView.add_separator()
        menuView.add_command(label='Height', command=self.change_to_height)
        menubar.add_cascade(label='View', menu=menuView)

        self.config(menu=menubar)

    def fonction(self, x):
        p = 0.15
        if x <= -p:
            return 0
        elif x >= p:
            return 1
        else:
            return 1/2+x/(2*p)

    def askdensity(self):
        fenetre = Toplevel()
        fenetre.geometry('200x50+500+450')
        fenetre.title('Size')

        value = StringVar()
        entree = Entry(fenetre, textvariable=value)
        entree.pack()

        def action():
            self.size = int(value.get())
            self.square_size = self.zone_dessin_size / self.size
            fenetre.quit()
            fenetre.destroy()
            self.generer()

        b = Button(fenetre, text="Valider", command=action)
        b.pack()
        b.bind("<Return>", action)

        fenetre.mainloop()

    def generer(self):
        # N points pris aléatoirement pour représenter les zones à fortes densités
        N = self.size//4
        points = [(rd.randint(0, self.size), rd.randint(0, self.size), 2*rd.randint(0, 1)-1, rd.randint(0, self.alti_max)) for k in range(N)]

        for i in range(self.size):
            for j in range(self.size):
                d = 0
                alti = 0
                for k in range(len(points)):
                    d += rd.uniform(0.7, 1)*points[k][2]/(np.sqrt((i-points[k][0])**2+(j-points[k][1])**2)+1)
                    alti += points[k][3]
                d = self.fonction(d)
                alti = alti/N
                color = rgb_to_hex(int(250 - 200 * d), int(255 - 90 * d), int(254 - 200 * d))
                rect = Rectangle(self.zone_dessin, self.square_size*i, self.square_size*j, self.square_size, self.square_size, color, d, alti)
                self.matrix[i][j] = rect

    def devient_en_feu(self, rect):
        i, j = int(rect.get_pos()[0]//self.square_size), int(rect.get_pos()[1]//self.square_size)
        print(i, j)
        self.matrix[i][j].effacer()
        self.matrix[i][j].change_state("burning")
        self.matrix[i][j] = rect

    def change_to_height(self):
        for i in range(self.size):
            for j in range(self.size):
                self.zone_dessin.itemconfig(self.matrix[i][j], fill=rgb_to_hex(int(255/100 * self.matrix[i][j].alti), int(255/100 * self.matrix[i][j].alti), int(255/100 * self.matrix[i][j].alti)))

    def change_to_density(self):
        for i in range(self.size):
            for j in range(self.size):
                self.zone_dessin.itemconfig(self.matrix[i][j], fill=rgb_to_hex(int(250 - 200 * self.matrix[i][j].density), int(255 - 90 * self.matrix[i][j].density), int(254 - 200 * self.matrix[i][j].density)))

    def init_fire(self, event):
        x, y = event.x, event.y
        i, j = int(x//self.square_size), int(y//self.square_size)
        rect = Rectangle(self.zone_dessin, self.square_size * i, self.square_size * j, self.square_size,
                         self.square_size, "red", None, self.matrix[i][j].alti)
        self.devient_en_feu(rect)
        self.liste_en_feu.append(rect)

    def propagation(self, event):
        n_liste_en_feu = []
        for b in self.liste_en_feu:
            i, j = int(b.get_pos()[0]), int(b.get_pos()[1])
            for i_ in range(3):
                for j_ in range(3):
                    i_, j_ = i_-1, j_-1
                    if i+i_<self.size and j+j_<self.size and i-i_>=0 and j-j_>=0 and self.matrix[i+i_][j+j_].color!="red" and rd.uniform(0, 1)<self.matrix[i+i_][j+j_].density:
                        rect = Rectangle(self.zone_dessin, self.square_size * (i+i_), self.square_size * (j+j_), self.square_size,
                                         self.square_size, "red", None, self.matrix[i+i_][j+j_].alti)
                        self.devient_en_feu(rect)
                        n_liste_en_feu.append(rect)
        self.liste_en_feu = self.liste_en_feu + n_liste_en_feu


class ZoneAffichage(Canvas):
    def __init__(self, parent, largeur, hauteur):
        Canvas.__init__(self, parent, width=largeur, height=hauteur)


if __name__=="__main__":
    f = Forest(200)
    f.mainloop()
