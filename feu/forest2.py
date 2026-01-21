import numpy as np
import random as rd
import matplotlib.patches as p
from tkinter import *
from formes import Rect
import time
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from PIL import Image, ImageTk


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


def agrandir(image, k):
    (haut, large, rgba) = image.shape
    (haut, large, rgba) = (int(haut * k), int(large * k), rgba)
    cop = np.zeros((haut, large, rgba), dtype=np.uint8)
    for i in range(len(cop)):
        for j in range(len(cop[i])):
            cop[i][j] = image[int(i / k)][int(j / k)]
    return cop


class Fenetre(Tk):
    def __init__(self):
        Tk.__init__(self)
        self.geometry('800x650+200+10')


class Forest:
    def __init__(self, n, fenetre:Fenetre):
        self.fenetre = fenetre
        self.size = n
        self.H = [[0 for _ in range(self.size)] for _ in range(self.size)]  # matrice humidité
        self.T = [[0 for _ in range(self.size)] for _ in range(self.size)]  # matrice température
        self.P = [[rd.uniform(0, 1) for _ in range(self.size)] for _ in range(self.size)]  # matrice densité
        self.A = [[0 for _ in range(self.size)] for _ in range(self.size)]   # matrice altitude
        self.V = [[(0, 0) for _ in range(self.size)] for _ in range(self.size)]   # matrice du vent (vx, vy)
        self.image = Image.new("RGB", (self.size, self.size))
        self.px = self.image.load()
        self.fact = 6

    def init_forest(self):
        n = self.size
        N = n//2
        points = [(rd.randint(0, n), rd.randint(0, n), 2*rd.uniform(0, 1)-1) for k in range(N)]

        for i in range(n):
            for j in range(n):
                pij = 0
                for k in range(len(points)):
                    pij += points[k][2] / (((i - points[k][0]) ** 2 + (j - points[k][1]) ** 2)**(1/2) + 1)
                pij = fonction(pij)
                self.P[i][j] = pij
                color = (int(250 - 200 * pij), int(255 - 90 * pij), int(254 - 200 * pij), 255)
                self.px[i,j] = color

        self.image = self.image.resize((self.fact*self.size, self.fact*self.size))
        test = ImageTk.PhotoImage(self.image)
        self.label = Label(image=test)
        self.label.image = test
        self.label.pack(side=TOP)

    def burning(self, i, j):
        self.image = self.image.resize((self.size, self.size))
        self.image.putpixel((i, j), (255, 0, 0))
        self.image = self.image.resize((self.fact * self.size, self.fact * self.size))
        img2 = ImageTk.PhotoImage(self.image)
        self.label.config(image=img2)
        self.label.image = img2


class Propagation:
    def __init__(self, forest:Forest):
        self.forest = forest
        self.burned = []
        self.burning = []

    def start(self, i, j):
        self.burning.append((i,j))
        self.forest.burning(i, j)

    def check(self, b):
        i, j = b
        ind = True
        for incrx, incry in {(-1, 0), (1, 0), (0, 1), (0, -1)}:
            if not (i+incrx, j+incry) in self.burning:
                ind = False
        return ind

    def propagate(self):
        new_burning = []
        for burning in self.burning:
            i, j = burning
            for incrx, incry in {(-1, 0), (1, 0), (0, 1), (0, -1)}:
                if not (i+incrx, j+incry) in self.burning:
                    if rd.uniform(0, 1)<self.forest.P[i+incrx][j+incry]:
                        new_burning.append((i+incrx, j+incry))
                        self.forest.burning(i+incrx, j+incry)
        self.burning += new_burning
        for burning in self.burning:
            if self.check(burning):
                self.burning.remove(burning)
        self.forest.fenetre.after(10, self.propagate)


if __name__ == "__main__":
    fenetre = Fenetre()
    forest = Forest(100, fenetre)
    forest.init_forest()
    prop = Propagation(forest)
    prop.start(50, 50)
    #prop.propagate()
    fenetre.mainloop()
