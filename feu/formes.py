class Forme:
    def __init__(self, canevas, x, y):
        self.__canevas = canevas
        self.__item = None
        self.__x = x
        self.__y = y

    def get_pos(self):
        return self.__x, self.__y

    def set_pos(self, x, y):
        self.__x = x
        self.__y = y

    def effacer(self):
        self.__canevas.delete(self.__item)

    def deplacement(self, dx, dy):
        self.__canevas.move(self.__item, dx, dy)
        self.__x += dx
        self.__y += dy

    def get_cavenas(self):
        return self.__canevas

    def set_item(self, item):
        self.__item = item

    def get_item(self):
        return self.__item

    def set_state(self, s):
        self.__canevas.itemconfig(self.__item, state=s)


class Rect(Forme):
    def __init__(self, canevas, x, y, l, h, color):
        Forme.__init__(self, canevas, x, y)
        item = canevas.create_rectangle(x, y, x + l, y + h, fill=color, width=0)
        self.set_item(item)
        self.__l = l
        self.__h = h
        self.color = color
        self.canevas = canevas
        self.state = "normal"

    def __str__(self):
        x, y = self.get_pos()
        return f"Rectangle d'origine {x},{y} et de dimensions {self.__l}x{self.__h}"

    def get_dim(self):
        return self.__l, self.__h

    def set_dim(self, l, h):
        self.__l = l
        self.__h = h

    def set_color(self, color):
        self.color = color

    def change_state(self, state):
        self.state = state

    def contient_point(self, x, y):
        x0, y0 = self.get_pos()
        return x0 <= x <= x0 + self.__l and \
            y0 <= y <= y0 + self.__h

    def redimension_par_points(self, x0, y0, x1, y1):
        self.set_pos(min(x0, x1), min(y0, y1))
        self.__l = abs(x0 - x1)
        self.__h = abs(y0 - y1)

class Rectangle(Forme):
    def __init__(self, canevas, x, y, l, h, color, density, alti):
        Forme.__init__(self, canevas, x, y)
        item = canevas.create_rectangle(x, y, x + l, y + h, fill=color, width=0)
        self.set_item(item)
        self.__l = l
        self.__h = h
        self.color = color
        self.canevas = canevas
        self.state = "normal"
        self.density = density
        self.alti = alti

    def __str__(self):
        x, y = self.get_pos()
        return f"Rectangle d'origine {x},{y} et de dimensions {self.__l}x{self.__h}"

    def get_dim(self):
        return self.__l, self.__h

    def set_dim(self, l, h):
        self.__l = l
        self.__h = h

    def set_color(self, color):
        self.color = color

    def change_state(self, state):
        self.state = state

    def contient_point(self, x, y):
        x0, y0 = self.get_pos()
        return x0 <= x <= x0 + self.__l and \
            y0 <= y <= y0 + self.__h

    def redimension_par_points(self, x0, y0, x1, y1):
        self.set_pos(min(x0, x1), min(y0, y1))
        self.__l = abs(x0 - x1)
        self.__h = abs(y0 - y1)


