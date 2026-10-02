""" Block """
from copy import copy
from math import sqrt, sin, cos, atan, radians
from objects.line import Point, Side
from objects.misc import U, universal_drawing

# Bloc
class Block:
    """ Bloc dans la grille:
    - coordonnées au centre du bloc
    - angle par lequel le bloc est tourné
    - texture renseignée avec son chemin relatif
    - taille a et b
    """
    def __init__(self, coord: tuple, angle, texture_path: str, size: tuple):
        self.x = coord[0]
        self.y = coord[1]
        self.angle = angle % 360
        self.a = size[0]
        self.b = size[1]
        self.texture_path = texture_path
        self.set_corners()
        self.set_drawing_point()
        self.set_sides()

    def set_corners(self):
        """ Trouve les coordonnées des 4 coins du rectangle """
        # Grosse formule, voir schéma de la mort.png
        alpha = self.angle
        L = sqrt((self.a / 2) ** 2 + (self.b / 2 ) ** 2)
        beta = radians(alpha) + atan((self.a/2)/(self.b/2))
        l1 = L * sin(beta)
        l2 = L * cos(beta)
        
        xa = self.x + l1
        ya = self.y - l2
        xb, yb = xa - (self.b * sin(radians(self.angle))), ya + (self.b * cos(radians(self.angle)))
        xc, yc = xb - (self.a * cos(radians(self.angle))), yb - (self.a * sin(radians(self.angle)))
        xd, yd = xc + (self.b * sin(radians(self.angle))), yc - (self.b * cos(radians(self.angle)))

        self.pointa = Point(xa, ya)
        self.pointb = Point(xb, yb)
        self.pointc = Point(xc, yc)
        self.pointd = Point(xd, yd)

    def set_sides(self):
        """ Trouve les"""
        self.sideab = Side(None, None, True)
        self.sidebc = Side(None, None, True)
        self.sidecd = Side(None, None, True)
        self.sideda = Side(None, None, True)
        self.sideab.set_equation_from_points(self.pointa, self.pointb, True)
        self.sidebc.set_equation_from_points(self.pointb, self.pointc, True)
        self.sidecd.set_equation_from_points(self.pointc, self.pointd, True)
        self.sideda.set_equation_from_points(self.pointd, self.pointa, True)
        self.sides = [self.sideab, self.sidebc, self.sidecd, self.sideda]

    def set_drawing_point(self):
        """ Trouve le point de dessin utilisé dans self.draw() """
        self.corners_to_test = [self.pointb, self.pointc, self.pointd]
        self.drawing_point = copy(self.pointa)
        for point in self.corners_to_test:
            if point.y < self.drawing_point.y:
                self.drawing_point = copy(point)
            if point.y == self.drawing_point.y and point.x < self.drawing_point.x:
                self.drawing_point = copy(point)
        self.drawing_point.x -= self.b * abs(sin(radians(self.angle)))

    def draw(self):
        """ Se dessine """
        universal_drawing((self.drawing_point.x, self.drawing_point.y), (self.a, self.b), self.texture_path, self.angle)