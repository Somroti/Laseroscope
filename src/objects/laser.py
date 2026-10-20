""" Le laser, l'essence même du jeu """
from copy import copy
from math import sqrt
from objects.block import Block
from objects.line import Point, Line
from objects.misc import screen


# Laser
class Laser(Line):
    """ Laser (ligne):
    - coordonnées
    - taille en fonction de la grille
    - texture renseignée avec son chemin relatif
    - direction en degrés (0 = vers le bas)
    """
    def __init__(self, coord: tuple, angle: int):
        self.angle = angle % 360

        super().__init__(None, None, True) # Line initialisée aléatoirement, pour ensuite appeler la méthode set_equation_from_angle_and_point()
        self.set_equation_from_angle_and_point(angle, Point(coord[0], coord[1]), True)
        self.end = None
        self.has_summonned = False

    def __eq__(self, other):
        if isinstance(other, Laser):
            return super().__eq__(other)
        return False

    def set_summon_variable(self, has_summoned: bool) -> None:
        """ Test """
        self.has_summonned = has_summoned

    def get_collision_points_in_zone(self, block_list: list) -> tuple:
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

    def get_closer_point(self, point_list: list, side_list: list) -> tuple:
        """ Trouve le point le plus proche de l'origine du laser """
        if len(point_list) > 1:
            selected_point = copy(point_list[0])
            selected_side = copy(side_list[0])
            for point_nb in range(1, len(point_list)):
                tested_point = copy(point_list[point_nb])
                tested_point_distance = sqrt((self.start.x - tested_point.x) ** 2 + (self.start.y - tested_point.y) ** 2)
                selected_point_distance = sqrt((self.start.x - selected_point.x) ** 2 + (self.start.y - selected_point.y) ** 2)
                if tested_point_distance < selected_point_distance:
                    selected_point = copy(tested_point)
                    selected_side = copy(side_list[point_nb])
        elif len(point_list) == 1:
            selected_point = copy(point_list[0])
            selected_side = copy(side_list[0])
        else:
            return None, None
        return selected_point, selected_side

    def test_collision(self, block_list: list, laser_list: list) -> list:
        """ Fait subir les collisions """
        collision_point_list, collision_side_list = self.get_collision_points_in_zone(block_list)
        end, side = copy(self.get_closer_point(collision_point_list, collision_side_list))
        if end is not None:
            self.end = copy(end)
            if side.reflective:
                #    (side.angle + 180) - (self.angle + 180) + side.angle
                # =  2 * side.angle - self.angle
                # Et (side.angle + 90) - (self.angle + 180) + side.angle + 90
                # =  2 * side.angle - self.angle
                angle = 2 * side.angle - self.angle
                laser_list.append(Laser((end.x, end.y), angle % 360))
                return laser_list
        return None

    def draw(self) -> None:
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
                screen.draw_line((255,0,0), (self.start.x, self.start.y), (infinite_value, self.slope * infinite_value + self.y_intercept))
            else:
                screen.draw_line((255,0,0), (self.start.x, self.start.y), (self.start.x, infinite_value))

        # Segment
        else:
            screen.draw_line((255,0,0), (self.start.x, self.start.y), (self.end.x, self.end.y))
