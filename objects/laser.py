from objects.line import Point, Line
from objects.misc import U, draw_line

# Laser
class Laser(Line):
    """Laser (droite):
    - coordonnées
    - taille en fonction de la grille
    - texture renseignée avec son chemin relatif
    - direction en degrés (0 = vers le bas)
    """
    def __init__(self, coord: tuple, angle):
        self.angle = angle
        while not self.angle < 360:
            self.angle -= 360

        super().__init__(None, None, True) # Line initialisée aléatoirement, pour ensuite appeller la méthode set_equation_from_angle_and_point()
        self.set_equation_from_angle_and_point(angle, Point(coord[0], coord[1]), True)
     
    def draw(self):
        """ Se dessine """
        # "Demi droite" = segment giga long (sinon impossible à dessiner)
        if self.end is None:
            # Valeur très grande
            if self.go_right:
                valeur_infinie = 1000000
            else:
                valeur_infinie = -1000000

            # Dessin différent si droite verticale (pas de mx + p)
            if self.slope is not None:
                draw_line((255,0,0), (self.start.x, self.start.y), (valeur_infinie, self.slope * valeur_infinie + self.y_intercept), U/7.5)
            else:
                draw_line((255,0,0), (self.start.x, self.start.y), (self.start.x, valeur_infinie), U/7.5)
        # Segment
        else:
            draw_line((255,0,0), (self.start.x, self.start.y), (self.end.x, self.end.y), U/7.5)

