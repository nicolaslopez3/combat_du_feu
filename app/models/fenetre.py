
from app.models.zone_affichage import ZoneAffichage
from tkinter import Tk, TOP

# Window and drawing area setup

class Fenetre(Tk):
    def __init__(self):
        Tk.__init__(self)
        self.geometry('800x650+200+10')
        self.zone_dessin_size = 600
        self.zone_dessin = ZoneAffichage(self, self.zone_dessin_size, self.zone_dessin_size)
        self.zone_dessin.pack(side=TOP)