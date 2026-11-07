""" Le laser, l'essence même du jeu """
from math import sqrt, cos, sin, asin, radians, degrees
from objects.block import Block
from objects.block_types import *
from objects.line import *
from objects.misc import screen, Color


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
    def __init__(self, coord: tuple[float,float], angle: float, color: dict = Color.RED, source: Side = None, intensity: float = 20000, actual_medium: str | None = None) -> None:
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

        # Intensité lumineuse en W/m²
        self.intensity = intensity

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

                # Miroir: réflexion TOTALE
                if not isinstance(block, OpticalMedium):
                    intensity = self.intensity
                else:
                    # Soit Ii et Ir les intensités lumineuses des rayons incident et réfléchit respectivement,
                    # R le coefficient de réflexion en intensité, n1 et n2 les indices de réfraction des 2 milieux
                    # et i1 et i2 les angles de réflexion et réfracion respectivement

                    if self.actual_medium is None: # None = air
                        n1 = 1 # Approximation de l'air
                        n2 = block.get_refraction_index(self.wavelength)
                    else:
                        n1 = block.get_refraction_index(self.wavelength)
                        n2 = 1 # Approximation de l'air

                    i1 = abs(self.angle + 180 - (side.angle + 90))

                    #     n1 * sin(i1) = n2 * sin(i2)
                    # <=> (n1 * sin(i1)) / n2 = sin(i2)            (n2 != 0)
                    # <=> i2 = arcsin(n1 * sin(i1) / n2)
                    i2 = degrees(asin(n1 * sin(radians(i1)) / n2))

                    # On a Ir = R * Ii
                    # rs = (n1 * cos(i1) - n2 * cos(i2)) / (n1 * cos(i1) + n2 * cos(i2))
                    # rp = (n2 * cos(i1) - n1 * cos(i2)) / (n2 * cos(i1) + n1 * cos(i2))
                    # R = (rs² + rp²) / 2

                    rs = (n1 * cos(radians(i1)) - n2 * cos(radians(i2))) / (n1 * cos(radians(i1)) + n2 * cos(radians(i2)))
                    rp = (n2 * cos(radians(i1)) - n1 * cos(radians(i2))) / (n2 * cos(radians(i1)) + n1 * cos(radians(i2)))
                    R = (rs ** 2 + rp ** 2) / 2
                    print(n1, n2, cos(radians(i1)), cos(radians(i2)))
                    intensity = R * self.intensity

                print(f"Réflexion {intensity}")
                if 1000 <= intensity <= 20000: # Intensité < 1000 ou > 20000: laser n'apparait pas (trop faible ou trop fort))
                    added_lasers.append(Laser((end.x, end.y), angle % 360, self.color, side, intensity))

            if side.refractive:
                if self.angle + 180 - (side.angle + 90) > 0:
                    angle = side.angle - 90 + i2
                else:
                    angle = side.angle - 90 - i2

                # Soit It l'intensité lumineuse du rayons réfracté
                # On a It = Ii - Ir
                intensity = self.intensity - intensity

                print(f"Réfraction {intensity}")
                if 1000 <= intensity <= 20000: # Intensité < 1000 ou > 20000: laser n'apparait pas (trop faible ou trop fort)
                    added_lasers.append(Laser((end.x, end.y), angle % 360, self.color, side, intensity, block))

        return added_lasers

    def draw(self) -> None:
        """ Se dessine """
        match self.intensity:
            case self.intensity if self.intensity < 1000:
                opacity = 0
            case self.intensity if 1000 <= self.intensity <= 20000:
                opacity = (self.intensity - 1000) * 255 // 19000
            case self.intensity if 20000 < self.intensity:
                opacity = 255

        # "Demi droite" = segment giga long (sinon impossible à dessiner)
        if self.end is None:
            # Valeur très grande
            if self.go_right:
                infinite_value = 1000000
            else:
                infinite_value = -1000000

            # Dessin différent si droite verticale (pas de mx + p)
            if self.slope is not None:
                screen.draw_line(self.rgb, (self.start.x, self.start.y), (infinite_value, self.slope * infinite_value + self.y_intercept), opacity)
            else:
                screen.draw_line(self.rgb, (self.start.x, self.start.y), (self.start.x, infinite_value), opacity)

        # Segment
        else:
            screen.draw_line(self.rgb, (self.start.x, self.start.y), (self.end.x, self.end.y), opacity)
