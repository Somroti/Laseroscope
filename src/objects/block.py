""" Bloc de base """
from math import sqrt, sin, cos, atan, radians
from objects.line import Point, Side
from objects.misc import Color, screen, barycentric_formula, to_absolute_path
from pygame.image import load

# Bloc
class Block:
    """ Bloc dans la grille:
    - coordonnées au centre du bloc
    - angle par lequel le bloc est tourné
    - texture renseignée avec son chemin relatif
    - taille a et b
    """
    def __init__(self, coord: tuple[float,float], angle: float, texture_path: str,
                 size: tuple) -> None:
        self.trigger_id = None
        self.color = None
        self.type = None
        self.x = coord[0]
        self.y = coord[1]
        self.angle = angle % 360
        self.a = size[0]
        self.b = size[1]
        self.texture_path = texture_path
        self.sides = None
        self.set_corners()
        self.set_drawing_point()
        self.set_sides()
        self.image = load(to_absolute_path(self.texture_path)).convert_alpha()

    def to_dict(self):
        dict_res = {"x": self.x, "y": self.y, "angle": self.angle, "type": self.type}
        if self.type == "LaserGenerator":
            dict_res["color"] = self.color["name"]

        if (self.type == "Sensor" or self.type == "DisappearingBlock" or self.type == "LaserGenerator"
                or self.type == "MovingBlock"):
            dict_res["trigger_id"] = self.trigger_id

        if self.type == "DiamondMedium" \
        or self.type == "GlassMedium" \
        or self.type == "WaterMedium" \
        or self.type == "OpticalMedium":
            dict_res["size"] = (self.a, self.b)

        if self.type == "OpticalMedium":
            dict_res["rgb_color"] = self.rgb_color
            dict_res["cauchys_coefficients"] = self.cauchys_coefficients

        if self.type == "MovingBlock":
            dict_res["coord2"] = self.coord2
        return dict_res

    def set_corners(self) -> None:
        """ Trouve les coordonnées des 4 coins du rectangle """
        # Grosse formule, voir schéma de la mort.png
        alpha = (360 - self.angle) % 360
        L = sqrt((self.a / 2) ** 2 + (self.b / 2 ) ** 2)
        beta = radians(alpha) + atan((self.a / 2) / (self.b / 2))
        l1 = L * sin(beta)
        l2 = L * cos(beta)
        
        xa = self.x + l1
        ya = self.y - l2
        match alpha:
            case 0:
                xb, yb = xa, ya + self.b
                xc, yc = xb - self.a, yb
                xd, yd = xc, yc - self.b
            case 90:
                xb, yb = xa - self.b, ya
                xc, yc = xb, yb - self.a
                xd, yd = xc + self.b, yc
            case 180:
                xb, yb = xa, ya - self.b
                xc, yc = xb + self.a, yb
                xd, yd = xc, yc + self.b
            case 270:
                xb, yb = xa + self.b, ya
                xc, yc = xb, yb + self.a
                xd, yd = xc - self.b, yc
            case alpha if 0 < alpha < 90:
                xb, yb = xa - (self.b * sin(radians(alpha % 90))), ya + (self.b * cos(radians(alpha % 90)))
                xc, yc = xb - (self.a * cos(radians(alpha % 90))), yb - (self.a * sin(radians(alpha % 90)))
                xd, yd = xc + (self.b * sin(radians(alpha % 90))), yc - (self.b * cos(radians(alpha % 90)))
            case alpha if 90 < alpha < 180:
                xb, yb = xa - (self.b * cos(radians(alpha % 90))), ya - (self.b * sin(radians(alpha % 90)))
                xc, yc = xb + (self.a * sin(radians(alpha % 90))), yb - (self.a * cos(radians(alpha % 90)))
                xd, yd = xc + (self.b * cos(radians(alpha % 90))), yc + (self.b * sin(radians(alpha % 90)))
            case alpha if 180 < alpha < 270:
                xb, yb = xa + (self.b * sin(radians(alpha % 90))), ya - (self.b * cos(radians(alpha % 90)))
                xc, yc = xb + (self.a * cos(radians(alpha % 90))), yb + (self.a * sin(radians(alpha % 90)))
                xd, yd = xc - (self.b * sin(radians(alpha % 90))), yc + (self.b * cos(radians(alpha % 90)))
            case alpha if 270 < alpha < 360:
                xb, yb = xa + (self.b * cos(radians(alpha % 90))), ya + (self.b * sin(radians(alpha % 90)))
                xc, yc = xb - (self.a * sin(radians(alpha % 90))), yb + (self.a * cos(radians(alpha % 90)))
                xd, yd = xc - (self.b * cos(radians(alpha % 90))), yc - (self.b * sin(radians(alpha % 90)))

        self.pointa = Point(xa, ya)
        self.pointb = Point(xb, yb)
        self.pointc = Point(xc, yc)
        self.pointd = Point(xd, yd)

    def set_sides(self) -> None:
        """ Trouve les côtés du rectangle """
        if self.sides is None:
            self.sideab = Side(None, None, True)
            self.sidebc = Side(None, None, True)
            self.sidecd = Side(None, None, True)
            self.sideda = Side(None, None, True)
            
        self.sideab.set_equation_from_points(self.pointa, self.pointb, True)
        self.sidebc.set_equation_from_points(self.pointb, self.pointc, True)
        self.sidecd.set_equation_from_points(self.pointc, self.pointd, True)
        self.sideda.set_equation_from_points(self.pointd, self.pointa, True)
        self.sides = [self.sideab, self.sidebc, self.sidecd, self.sideda]

    def set_drawing_point(self) -> None:
        """ Trouve le point de dessin utilisé dans self.draw() """
        self.corners_to_test = [self.pointb, self.pointc, self.pointd]
        self.drawing_point = self.pointa.copy()
        for point in self.corners_to_test:
            if point.y < self.drawing_point.y \
                or (point.y == self.drawing_point.y and point.x < self.drawing_point.x):
                self.drawing_point = point.copy()

        match self.angle:
            case 0:
                self.drawing_point = self.pointd
            case self.angle if 0 < 360 - self.angle < 90 or 180 < 360 - self.angle < 270:
                self.drawing_point.x -= self.b * abs(sin(radians(360 - self.angle)))
            case self.angle if 90 < 360 - self.angle < 180 or 270 < 360 - self.angle < 360:
                self.drawing_point.x -= self.a * abs(cos(radians(360 - self.angle)))

    def is_point_in_block(self, mouse_coords: tuple[float,float]) -> bool:
        """ Permet de calculer si un point est dans le bloc
        plus généralement les coordonnées de la souris et renvoie True ou False"""
        point_mouse_coords = Point(mouse_coords[0], mouse_coords[1])
        """ Premier Triangle ABC """
        a, b, c = barycentric_formula(self.pointa, self.pointb, self.pointc, point_mouse_coords)
        """ Deuxieme triangle ACD """
        a2, b2, c2 = barycentric_formula(self.pointa, self.pointd, self.pointc, point_mouse_coords)
        if (a >= 0 and b >= 0 and c >= 0) or (a2 >= 0 and b2 >= 0 and c2 >= 0):
            return True
        return False

    def set_position(self, new_coords: tuple[float,float]) -> None:
        """ Permet de changer la position d'un bloc"""
        self.x = new_coords[0]
        self.y = new_coords[1]
        self.set_corners()
        self.set_drawing_point()
        self.set_sides()

    def set_angle(self, new_angle: float) -> None:
        """ Permet de changer l'angle d'un bloc"""
        self.angle = new_angle % 360
        self.set_corners()
        self.set_drawing_point()
        self.set_sides()

    def set_image(self, new_image: str) -> None:
        """ Permet de changer la texture """
        self.texture_path = new_image
        self.image = load(to_absolute_path(self.texture_path)).convert_alpha()

    def set_attribute_with_edit_interface(self, button_id: int, button_value: str) -> bool:
        """ Permet de changer un attribut via le bouton EDIT"""
        try:
            match button_id:
                case 101:
                    self.x = float(button_value)
                case 103:
                    self.y = float(button_value)
                case 105:
                    self.angle = int(button_value) % 360
                case 107:
                    for color in Color.COLORLIST:
                        if button_value == color["name"]:
                            self.color = color
            self.set_corners()
            self.set_drawing_point()
            self.set_sides()
            return True

        except ValueError:
            return False

        

    def get_attribute_id_for_edit_interface(self) -> list[int]:
        """ Renvoie la liste des id de boutons qui doivent apparaître,
        car ils correspondent à des attributs """
        list = [101, 102, 103, 104, 105, 106] # Coords xy + direction toujours là
        dict = self.to_dict()
        for attribute in dict:
            match attribute:
                case "color":
                    list.append(107)
                    list.append(108)
                case "trigger_id":
                    list.append(109)
                    list.append(110)
                case ["size"]:
                    list.append(111)
                    list.append(112)
                    list.append(113)
                    list.append(114)
                case["rgb_color"]:
                    list.append(115)
                    list.append(116)
                case["cauchys_coefficients"]:
                    list.append(117)
                    list.append(118)
                case["coord2"]:
                    list.append(119)
                    list.append(120)
                    list.append(121)
                    list.append(122)
        return list
                    

    def draw(self) -> None:
        """ Se dessine """
        screen.universal_drawing((self.drawing_point.x, self.drawing_point.y),
                                 (self.a, self.b), self.image, self.angle)