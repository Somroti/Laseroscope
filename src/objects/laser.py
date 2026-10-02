from objects.block import Block
from objects.line import Point, Line
from objects.misc import draw_line
from math import sqrt

# Laser
class Laser(Line):
    """Laser (droite):
    - coordonnées
    - taille en fonction de la grille
    - texture renseignée avec son chemin relatif
    - direction en degrés (0 = vers le bas)
    """
    def __init__(self, coord: tuple, angle):
        self.angle = angle % 360
        self.do_update_collision = True

        super().__init__(None, None, True) # Line initialisée aléatoirement, pour ensuite appeler la méthode set_equation_from_angle_and_point()
        self.set_equation_from_angle_and_point(angle, Point(coord[0], coord[1]), True)
        self.end = None

    def get_collision_points_in_zone(self, block_list: list) -> list:
        """ Trouve les points de la zone par lesquels le laser coupe les côtés des blocs de la zone """
        collision_point_list = []
        collision_side_list = []
        for element in block_list:
            if isinstance(element, Block):
                for side in element.sides:
                    collision_point = self.get_collision_with_line(side)
                    if collision_point is not None:
                        collision_point_list.append(collision_point)
                        collision_side_list.append(side)
        return collision_point_list, collision_side_list

    def get_closer_point(self, point_list: list, side_list: list):
        """ Trouve le point le plus proche de l'origine du laser """
        if len(point_list) > 1:
            selected_point = point_list[0]
            selected_side = side_list[0]
            for point_nb in range(1, len(point_list)):
                tested_point = point_list[point_nb]
                tested_point_distance = sqrt((self.start.x - tested_point.x) ** 2 + (self.start.y - tested_point.y) ** 2)
                selected_point_distance = sqrt((self.start.x - selected_point.x) ** 2 + (self.start.y - selected_point.y) ** 2)
                if tested_point_distance < selected_point_distance:
                    selected_point = tested_point
                    selected_side = side_list[point_nb]
        elif len(point_list) == 1:
            selected_point = point_list[0]
            selected_side = side_list[0]
        else:
            return None, None
        return selected_point, selected_side

    def test_collision(self, block_list: list, laser_list: list):
        """ Fait subir les collisions """
        if self.do_update_collision:
            self.do_update_collision = False
            collision_point_list, collision_side_list = self.get_collision_points_in_zone(block_list)
            end, side = self.get_closer_point(collision_point_list, collision_side_list)
            if end is not None:
                self.end = end
                if side.reflective:
                    angle =  side.angle - self.angle + 90
                    laser_list.append(Laser((end.x, end.y), angle))
                    return laser_list

    def draw(self):
        """ Se dessine """
        # "Demi droite" = segment giga long (sinon impossible à dessiner)
        if self.end is None:
            # Valeur très grande
            if self.go_right:
                infinite_value = 1000000
            else:
                infinite_value = -1000000

            # Dessin différent si droite verticale (pas de mx + p)
            if self.slope is not None:
                draw_line((255,0,0), (self.start.x, self.start.y), (infinite_value, self.slope * infinite_value + self.y_intercept))
            else:
                draw_line((255,0,0), (self.start.x, self.start.y), (self.start.x, infinite_value))
        # Segment
        else:
            draw_line((255,0,0), (self.start.x, self.start.y), (self.end.x, self.end.y))

