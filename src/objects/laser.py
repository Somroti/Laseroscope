""" Le laser, l'essence même du jeu """
from math import sqrt, cos, sin, asin, radians, degrees
from objects.block import Block
from objects.block_types import *
from objects.geometry import *
from objects.misc import screen, Color, is_direction_superior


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
    def __init__(self, coord: tuple[float,float], direction: float, color: dict = Color.RED, source: LineSide = None, intensity: float = 20000, actual_medium: Block | None = None) -> None:
        self.direction = direction % 360

        super().__init__(None, None, True) # Line initialisée aléatoirement, pour ensuite appeler la méthode set_equation_from_direction_and_point()
        self.set_equation_from_direction_and_point(direction, Point(coord[0], coord[1]), True)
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

    def get_collision_points_in_zone(self, block_list: list[Block]) -> tuple[list[Point], list[LineSide|ArcSide], list[Block]]:
        """ Trouve les points de la zone par lesquels le laser coupe les côtés des blocs de la zone """
        collision_point_list = []
        collision_side_list = []
        collision_block_list = []

        for element in block_list:
            if isinstance(element, Block):
                for side in element.sides:
                    if not side.ignore and side != self.source:
                        if isinstance(side, LineSide):
                            collision_point = side.get_collision_with_line(self)
                            if collision_point is not None:
                                collision_point_list.append(collision_point)
                                collision_side_list.append(side)
                                collision_block_list.append(element)
                        else:
                            collision_points = side.get_collision_with_line(self)
                            if collision_points is not None:
                                for collision_point in collision_points:
                                    collision_point_list.append(collision_point)
                                    collision_side_list.append(side)
                                    collision_block_list.append(element)                       

        return collision_point_list, collision_side_list, collision_block_list

    def get_closest_point(self, point_list: list[Point], side_list: list[LineSide|ArcSide], block_list: list[Block]) -> tuple[Point, LineSide|ArcSide, Block] | tuple[None, None, None]:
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
        if end is not None and side is not None:
            if isinstance(side, ArcSide):
                side = side.get_tangente_of_a_point(end)

            self.end = end

            do_refraction = False

            # RÉFLEXION (si présente)
            if side.reflective:
                #    (side.direction + 180) - (self.direction + 180) + side.direction
                # =  2 * side.direction - self.direction
                # Et (side.direction + 90) - (self.direction + 180) + side.direction + 90
                # =  2 * side.direction - self.direction

                # direction -> direction
                # != i1 ou i2 etc -> écartement même si même unité
                direction = 2 * side.direction - self.direction

                # Miroir: réflexion TOTALE
                if not isinstance(block, OpticalMedium):
                    reflection_intensity = self.intensity

                else:
                    if not block.is_color_blocked(self.color):
                        do_refraction = True
                        # Soit Ii et Ir les intensités lumineuses des rayons incidents et réfléchit respectivement,
                        # R le coefficient de réflexion en intensité, n1 et n2 les indices de réfraction des 2 milieux,
                        # et i1 et i2 les angles incidents et de réfraction respectivement

                        if self.actual_medium is None: # None = air
                            n1 = 1 # Approximation de l'air
                            n2 = block.get_refraction_index(self.wavelength)
                        else:
                            n1 = block.get_refraction_index(self.wavelength)
                            n2 = 1 # Approximation de l'air

                        # print(self.direction, side.direction)
                        if (self.direction + 180) % 360 == (side.direction + 90) % 360 or (self.direction + 180) % 360 == (side.direction - 90) % 360:
                            i1 = 0
                        elif is_direction_superior((self.direction + 180) % 360, side.direction):
                            if is_direction_superior((self.direction + 180) % 360, (side.direction + 90) % 360):
                                i1 = ((self.direction + 180) % 360 - (side.direction + 90) % 360) % 360
                            else:
                                i1 = ((side.direction + 90) % 360 - (self.direction + 180) % 360) % 360
                        else:
                            if is_direction_superior((self.direction + 180) % 360, (side.direction - 90) % 360):
                                i1 = ((self.direction + 180) % 360 - (side.direction - 90) % 360) % 360
                            else:
                                i1 = ((side.direction - 90) % 360 - (self.direction + 180) % 360) % 360
                        # print(i1)

                        # angle limite, par défaut inexistant
                        ilim = 1000 # Valeur abusée (pas de ilim)
                        if n2/n1 < 1: # Condition d'existence
                            #     sin(ilim) = n2 / n1
                            # <=> ilim = arcsin(n2/n1)
                            ilim = degrees(asin(n2/n1))

                        if i1 > ilim:
                            # Réflexion totale:
                            reflection_intensity = self.intensity

                            # Pas de réfraction
                            do_refraction = False

                        else:
                            if i1 == 0:
                                reflection_intensity = 0
                            else:
                                #     n1 * sin(i1) = n2 * sin(i2)
                                # <=> (n1 * sin(i1)) / n2 = sin(i2)            (n2 != 0)
                                # <=> i2 = arcsin(n1 * sin(i1) / n2)
                                i2 = degrees(asin(n1 * sin(radians(i1)) / n2))
                                # print(i2)

                                # On a Ir = R * Ii
                                # rs = (n1 * cos(i1) - n2 * cos(i2)) / (n1 * cos(i1) + n2 * cos(i2))
                                # rp = (n2 * cos(i1) - n1 * cos(i2)) / (n2 * cos(i1) + n1 * cos(i2))
                                # R = (rs² + rp²) / 2

                                # Polarisation s
                                rs = (n1 * cos(radians(i1)) - n2 * cos(radians(i2))) / (n1 * cos(radians(i1)) + n2 * cos(radians(i2)))
                                # Polarisation p
                                rp = (n2 * cos(radians(i1)) - n1 * cos(radians(i2))) / (n2 * cos(radians(i1)) + n1 * cos(radians(i2)))
                                R = (rs ** 2 + rp ** 2) / 2
                                reflection_intensity = R * self.intensity

                    else:
                        reflection_intensity = 0

                medium = self.actual_medium

                # print(f"Réflexion {reflection_intensity}")
                if 1000 <= reflection_intensity <= 20000: # Intensité < 1000 ou > 20000: laser n'apparait pas (trop faible ou trop fort))
                    added_lasers.append(Laser((end.x, end.y), direction % 360, self.color, side, reflection_intensity, medium))

                if side.refractive and do_refraction:
                    # RÉFRACTION (si présente)
                    
                    # Soit It l'intensité lumineuse du rayons réfracté
                    # On a It = Ii - Ir
                    refraction_intensity = self.intensity - reflection_intensity

                    if i1 == 0:
                        direction = self.direction
                        refraction_intensity = self.intensity
                    elif is_direction_superior((self.direction + 180) % 360, side.direction):
                        if is_direction_superior((self.direction + 180) % 360, (side.direction - 90) % 360):
                            direction = side.direction - 90 - i2
                        else:
                            direction = side.direction - 90 + i2
                    else:
                        if is_direction_superior((self.direction + 180) % 360, (side.direction + 90) % 360):
                            direction = side.direction + 90 - i2
                        else:
                            direction = side.direction + 90 + i2

                    if self.actual_medium is None:
                        medium = block
                    else:
                        medium = None

                    # print(f"Réfraction {refraction_intensity}")
                    if 1000 <= refraction_intensity <= 20000: # Intensité < 1000 ou > 20000: laser n'apparait pas (trop faible ou trop fort)
                        added_lasers.append(Laser((end.x, end.y), direction % 360, self.color, side, refraction_intensity, medium))

                # print(n1, n2, i1, ilim)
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
                infinite_value = 10000
            else:
                infinite_value = -10000

            # Dessin différent si droite verticale (pas de mx + p)
            if self.slope is not None:
                screen.draw_line(self.rgb, (self.start.x, self.start.y), (infinite_value, self.slope * infinite_value + self.y_intercept), opacity)
            else:
                screen.draw_line(self.rgb, (self.start.x, self.start.y), (self.start.x, infinite_value), opacity)

        # Segment
        else:
            screen.draw_line(self.rgb, (self.start.x, self.start.y), (self.end.x, self.end.y), opacity)
