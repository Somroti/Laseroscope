""" Le laser, l'essence même du jeu """
from math import sqrt, sin, asin, radians, degrees
from objects.block import Block
from objects.line import *
from objects.misc import screen


# Laser
class Laser(Line):
    """ Laser (ligne):
    - coordonnées
    - taille en fonction de la grille
    - texture renseignée avec son chemin relatif
    - direction en degrés (0 = vers le bas)
    - côté source ignoré
    - milieu actuel (None: air)
    """
    def __init__(self, coord: tuple[float,float], angle: float, color: dict, source: Side, actual_medium: str | None = None) -> None:
        self.angle = angle % 360

        super().__init__(None, None, True) # Line initialisée aléatoirement, pour ensuite appeler la méthode set_equation_from_angle_and_point()
        self.set_equation_from_angle_and_point(angle, Point(coord[0], coord[1]), True)
        self.end = None

        # Côté source, ignoré pour éviter les bugs à cause de l'imprécision des flottants
        self.source = source

        # Couleur laser
        self.color = color
        self.rgb = color["rgb"]
        self.wavelength = color["wavelength"]

        # Medium
        self.actual_medium = actual_medium

    def __eq__(self, other) -> bool:
        if isinstance(other, Laser):
            return super().__eq__(other)
        return False

    def get_collision_points_in_zone(self, block_list: list[Block]) -> tuple[list[Point], list[Side], list[Block]]:
        """ Trouve les points de la zone par lesquels le laser coupe les côtés des blocs de la zone """
        collision_point_list = []
        collision_side_list = []
        collision_block_list = []

        for element in block_list:
            if isinstance(element, Block):
                for side in element.sides:
                    if not side.ignore and side != self.source:
                        collision_point = self.get_collision_with_line(side)
                        if collision_point is not None:
                            collision_point_list.append(collision_point)
                            collision_side_list.append(side)
                            collision_block_list.append(element)
        return collision_point_list, collision_side_list, collision_block_list

    def get_closest_point(self, point_list: list[Point], side_list: list[Side], block_list: list[Block]) -> tuple[Point, Side, Block] | tuple[None, None, None]:
        """ Trouve le point le plus proche de l'origine du laser """
        if len(point_list) > 1:
            selected_point = point_list[0]
            selected_side = side_list[0]
            selected_block = block_list[0]
            for point_nb in range(1, len(point_list)):

                tested_point = point_list[point_nb]
                tested_point_distance = sqrt((self.start.x - tested_point.x) ** 2 + (self.start.y - tested_point.y) ** 2)
                selected_point_distance = sqrt((self.start.x - selected_point.x) ** 2 + (self.start.y - selected_point.y) ** 2)

                if tested_point_distance < selected_point_distance:
                    selected_point = tested_point
                    selected_side = side_list[point_nb]
                    selected_block = block_list[point_nb]
        elif len(point_list) == 1:
            selected_point = point_list[0]
            selected_side = side_list[0]
            selected_block = block_list[0]
        else:
            return None, None, None
        return selected_point, selected_side, selected_block

    def test_collision(self, block_list: list[Block]):
        """ Fait subir les collisions """
        collision_point_list, collision_side_list, collision_block_list = self.get_collision_points_in_zone(block_list)
        end, side, block = self.get_closest_point(collision_point_list, collision_side_list, collision_block_list)
        
        added_lasers = []
        if end is not None:
            self.end = end

            if side.reflective:
                #    (side.angle + 180) - (self.angle + 180) + side.angle
                # =  2 * side.angle - self.angle
                # Et (side.angle + 90) - (self.angle + 180) + side.angle + 90
                # =  2 * side.angle - self.angle
                angle = 2 * side.angle - self.angle
                added_lasers.append(Laser((end.x, end.y), angle % 360, self.color, side))

            if side.refractive:
                if self.actual_medium is None:
                    i1 = side.angle + 90 - (self.angle + 180)
                    n2 = block.get_refraction_index(self.wavelength)
                    #     n1 * sin(i1) = n2 * sin(i2)
                    # <=> (n1 * sin(i1)) / n2 = sin(i2)            (n2 != 0)
                    # <=> i2 = arcsin(n1 * sin(i1) / n2)
                    i2 = degrees(asin(1 * sin(radians(i1)) / n2))
                    angle = side.angle - 90 + i2
                    added_lasers.append(Laser((end.x, end.y), angle % 360, self.color, side))

        return added_lasers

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
                screen.draw_line(self.rgb, (self.start.x, self.start.y), (infinite_value, self.slope * infinite_value + self.y_intercept))
            else:
                screen.draw_line(self.rgb, (self.start.x, self.start.y), (self.start.x, infinite_value))

        # Segment
        else:
            screen.draw_line(self.rgb, (self.start.x, self.start.y), (self.end.x, self.end.y))
