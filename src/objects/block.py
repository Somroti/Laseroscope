""" Bloc de base """
from math import sqrt, sin, cos, atan, radians
from objects.geometry import Point, Side, Line
from objects.misc import Color, screen, barycentric_formula, to_absolute_path
from pygame.image import load
from objects.block_types import *
from copy import deepcopy

# Bloc
class Block:
    """ Bloc dans la grille:
    - coordonnées au centre du bloc
    - direction vers laquelle le bloc est orienté
    - texture renseignée avec son chemin relatif
    - taille a et b
    """
    def __init__(self, coord: tuple[float,float], direction: float, texture_path: str,
                 size: tuple, can_be_rotated = False, line_direction: float|None = None, interval: str|None=None, antialiased=True) -> None:
        self.trigger_id = None
        self.color = None
        self.type = None
        self.x = coord[0]
        self.y = coord[1]
        self.direction = direction % 360
        self.a = size[0]
        self.b = size[1]
        self.texture_path = texture_path
        self.sides = None
        self.set_corners()
        self.set_drawing_point()
        self.set_sides()
        self.image = load(to_absolute_path(self.texture_path)).convert_alpha()
        self.antialiased = antialiased
        self.can_be_rotated = can_be_rotated # Décide si l'objet peut être bougé par le joueur ou non
        if line_direction is not None: # ligne associée au bloc s'il peut être modifié
            self.line = Line(None, None, True)
            self.line.set_equation_from_direction_and_point(float(line_direction), Point(self.x, self.y))

            if interval is not None:
                start = float(interval[:interval.find("-")])
                end = float(interval[interval.find("-")+1:])
            else:
                start = 0
                end = 1618

            if self.line.slope is not None:
                self.line.start = Point(start, start*self.line.slope+self.line.y_intercept)
                self.line.end = Point(end, end*self.line.slope+self.line.y_intercept)
            else:
                self.line.start = Point(self.line.y_intercept, start)
                self.line.end = Point(self.line.y_intercept, end)

        else:
            self.line = None
        
        self.surface = screen.get_surface((self.a, self.b), self.image, self.direction)
        self.update_surface()

    def to_dict(self):
        """ Renvoie un dictionnaire des attributs du bloc """
        dict_res = {"x": self.x, "y": self.y, "direction": self.direction, "type": self.type, "can_be_rotated": self.can_be_rotated}
        if self.type == "LaserGenerator":
            dict_res["color"] = self.color["name"]

        if (self.type == "Sensor" or self.type == "DisappearingBlock" or self.type == "LaserGenerator"
                or self.type == "MovingBlock"):
            dict_res["trigger_id"] = self.trigger_id

        if self.type == "DiamondMedium" \
        or self.type == "GlassMedium" \
        or self.type == "WaterMedium" \
        or self.type == "OpticalMedium" \
        or self.type == "FinishBlock":
            dict_res["size"] = (self.a, self.b)

        if self.type == "OpticalMedium":
            dict_res["rgb_color"] = self.rgb_color
            dict_res["cauchys_coefficients"] = self.cauchys_coefficients
            blocked_colors = []
            for i in self.blocked_colors:
                blocked_colors.append(i["name"])
            dict_res["blocked_colors"] = blocked_colors

        if self.type == "MovingBlock":
            dict_res["x"], dict_res["y"] = self.coord1
            dict_res["coord2"] = self.coord2
            
        if self.line is not None:
            dict_res["line"] = self.line.direction
            if self.line.slope is not None:
                interval = f"{self.line.start.x}-{self.line.end.x}"
            else:
                interval = f"{self.line.start.y}-{self.line.end.y}"
            dict_res["interval"] = interval

        else:
            dict_res["line"] = None
            dict_res["interval"] = None

        return dict_res

    def copy(self):
        return deepcopy(self)

    def set_corners(self) -> None:
        """ Trouve les coordonnées des 4 coins du rectangle """
        # Grosse formule, voir schéma de la mort.png
        alpha = (360 - self.direction) % 360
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

        match self.direction:
            case 0:
                self.drawing_point = self.pointd
            case self.direction if 0 < 360 - self.direction < 90 or 180 < 360 - self.direction < 270:
                self.drawing_point.x -= self.b * abs(sin(radians(360 - self.direction)))
            case self.direction if 90 < 360 - self.direction < 180 or 270 < 360 - self.direction < 360:
                self.drawing_point.x -= self.a * abs(cos(radians(360 - self.direction)))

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

    def set_direction(self, new_direction: float) -> None:
        """ Permet de changer la direction d'un bloc"""
        self.direction = new_direction % 360
        self.set_corners()
        self.set_drawing_point()
        self.set_sides()
        self.update_surface()

    def set_image(self, new_image: str) -> None:
        """ Permet de changer la texture """
        self.texture_path = new_image
        self.image = load(to_absolute_path(self.texture_path)).convert_alpha()
        self.update_surface()
       
    def update_surface(self) -> None:
        """ Met à jour la surface en mémoire """
        self.surface = screen.get_surface((self.a, self.b), self.image, self.direction, antialiasing=self.antialiased)

    def set_attribute_with_edit_interface(self, button_id: int, button_value: str) -> bool:
        """ Permet de changer un attribut via le bouton EDIT"""
        try:
            match button_id:
                case 101:
                    if self.type == "MovingBlock":
                        self.coord1 = (float(button_value), self.coord1[1])
                    else:
                        self.x = float(button_value)
                case 103:
                    if self.type == "MovingBlock":
                        self.coord1 = (self.coord1[0], float(button_value))
                    else:
                        self.y = float(button_value)
                case 105:
                    self.direction = int(button_value) % 360
                case 107:
                    new_color = None
                    for color in Color.COLORLIST:
                        if button_value.upper() == color["name"]:
                            new_color = color
                    if new_color is None:
                        raise ValueError("Incorrect color, not in COLORLIST")
                    self.color = new_color
                case 109:
                    self.trigger_id = int(button_value)
                case 111:
                    self.a = int(button_value)
                case 113:
                    self.b = int(button_value)
                case 115:
                    self.rgb_color = (int(button_value), self.rgb_color[1], self.rgb_color[2])
                case 117:
                    self.rgb_color = (self.rgb_color[0], int(button_value), self.rgb_color[2])
                case 119:
                    self.rgb_color = (self.rgb_color[0], self.rgb_color[1], int(button_value))
                case 121:
                    self.cauchys_coefficients = (float(button_value), self.cauchys_coefficients[1])
                case 123:
                    self.cauchys_coefficients = (self.cauchys_coefficients[0], float(button_value))
                case 125:
                    self.coord2 = (float(button_value), self.coord2[1])
                case 127:
                    self.coord2 = (self.coord2[0], float(button_value))
                case 129:
                    blocked_colors = []
                    for c in button_value:
                        if c != " ":
                            for color in Color.COLORLIST:
                                if c.upper() == color["name"][0]:
                                    blocked_colors.append(color)
                    self.blocked_colors = blocked_colors
                case 131:
                    self.can_be_rotated = bool(button_value)
                case 133:
                    if button_value != "":
                        self.line = Line(None, None, True)
                        self.line.set_equation_from_direction_and_point(float(button_value), Point(self.x, self.y))
                        start = 0
                        end = 1618

                        if self.line.slope is not None:
                            self.line.start = Point(start, start*self.line.slope+self.line.y_intercept)
                            self.line.end = Point(end, end*self.line.slope+self.line.y_intercept)
                        else:
                            self.line.start = Point(self.line.y_intercept, start)
                            self.line.end = Point(self.line.y_intercept, end)
                    else:
                        self.line = None
                case 135:
                    interval = button_value
                    if self.line is not None:
                        if interval is not None:
                            start = float(interval[:interval.find("-")])
                            end = float(interval[interval.find("-")+1:])
                        else:
                            start = 0
                            end = 1618

                        if self.line.slope is not None:
                            self.line.start = Point(start, start*self.line.slope+self.line.y_intercept)
                            self.line.end = Point(end, end*self.line.slope+self.line.y_intercept)
                        else:
                            self.line.start = Point(self.line.y_intercept, start)
                            self.line.end = Point(self.line.y_intercept, end)


            if self.type == "OpticalMedium" \
                or self.type == "DiamondMedium" \
                or self.type == "GlassMedium" \
                or self.type == "WaterMedium":
                self.set_size_and_colors((self.a, self.b), self.rgb_color)

            self.set_corners()
            self.set_drawing_point()
            self.set_sides()
            self.update_surface()

            return True

        except ValueError:
            return False   

    def get_attribute_id_for_edit_interface(self) -> tuple[list[int], dict]:
        """ Renvoie la liste des id de boutons qui doivent apparaître,
        car ils correspondent à des attributs """
        returned_list = [101, 102, 103, 104, 105, 106, 131, 132, 133, 134, 135, 136] # Coords xy + direction toujours là
        
        if self.line is not None:
            line = self.line.direction
            if self.line.slope is not None:
                interval = f"{self.line.start.x}-{self.line.end.x}"
            else:
                interval = f"{self.line.start.y}-{self.line.end.y}"
        else:
            line = None
            interval = None
        
        
        if self.type == "MovingBlock":
            returned_dict = {101: self.coord1[0], 103: self.coord1[1], 105: self.direction, 131: self.can_be_rotated, 133: line, 135: interval}
        else:
            returned_dict = {101: self.x, 103: self.y, 105: self.direction, 131: self.can_be_rotated, 133: line, 135: interval}
        dict_attribute = self.to_dict()
        for attribute in dict_attribute:
            match attribute:
                case "color":
                    returned_list.append(107)
                    returned_list.append(108)
                    returned_dict[107] = self.color["name"]
                case "trigger_id":
                    returned_list.append(109)
                    returned_list.append(110)
                    returned_dict[109] = self.trigger_id
                case "size":
                    returned_list.append(111)
                    returned_list.append(112)
                    returned_dict[111] = self.a
                    returned_list.append(113)
                    returned_list.append(114)
                    returned_dict[113] = self.b
                case "rgb_color":
                    returned_list.append(115)
                    returned_list.append(116)
                    returned_dict[115] = self.rgb_color[0]
                    returned_list.append(117)
                    returned_list.append(118)
                    returned_dict[117] = self.rgb_color[1]
                    returned_list.append(119)
                    returned_list.append(120)
                    returned_dict[119] = self.rgb_color[2]
                case "cauchys_coefficients":
                    returned_list.append(121)
                    returned_list.append(122)
                    returned_dict[121] = self.cauchys_coefficients[0]
                    returned_list.append(123)
                    returned_list.append(124)
                    returned_dict[123] = self.cauchys_coefficients[1]
                case "coord2":
                    returned_list.append(125)
                    returned_list.append(126)
                    returned_dict[125] = self.coord2[0]
                    returned_list.append(127)
                    returned_list.append(128)
                    returned_dict[127] = self.coord2[1]
                case "blocked_colors":
                    returned_list.append(129)
                    returned_list.append(130)
                    blocked_colors = ""
                    for color in self.blocked_colors:
                        blocked_colors += color["name"][0] + " "
                    returned_dict[129] = blocked_colors

        return returned_list, returned_dict
                    

    def draw(self) -> None:
        """ Se dessine """
        screen.universal_drawing((self.drawing_point.x, self.drawing_point.y), self.surface)