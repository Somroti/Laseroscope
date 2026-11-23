""" L'aspect purement géométrique: les points et les lignes """
from math import cos, sin, tan, atan, radians, degrees, isclose

class Point:
    """ Point :
    — coordonnées x et y
    """
    def __init__(self, x: float, y: float) -> None:
        self.x = x
        self.y = y

    def __eq__(self, other) -> bool:
        if isinstance(other, Point):
            return (self.x == other.x
                    and self.y == other.y)
        return False

    def copy(self):
        """ Se copie """
        return Point(self.x, self.y)

class Line:
    """ Droite, demi-droite ou segment :
    — coefficient directeur de la droite (m de y = mx+p). Si None, droite verticale
    — ordonnée à l'origine (p de y = mx+p). Si droite verticale, valeur de x (equation de droite: x = p)
    — si la ligne va vers la droite ou non (en bas → à droite et en haut → pas à droite)
    — le point de départ, si demi-droite ou segment (x, y)
    — le point d'arrivée, si segment (x, y)
    """

    def __init__(self, slope: float, y_intercept: float, go_right: bool, start = None, end = None) -> None:
        self.slope = slope
        self.y_intercept = y_intercept
        self.go_right = go_right
        self.start = start
        self.end = end
        self.direction = 0
        self.update_direction()

    def __eq__(self, other) -> bool:
            if isinstance(other, Line):
                return (self.slope == other.slope
                        and self.y_intercept == other.y_intercept
                        and self.go_right == other.go_right
                        and self.start == other.start
                        and self.end == other.end)
            return False

    def update_direction(self) -> None:
        """ Met à jour l'direction de la ligne """
        if self.slope is None: # Vertical
            if self.go_right:
                self.direction = 0
            else:
                self.direction = 180

        elif self.slope == 0:  # Horizontal
            if self.go_right:
                self.direction = 90
            else:
                self.direction = 270

        else:
            if 0 < self.slope:
                if self.go_right:
                    self.direction = degrees(atan(1 / self.slope))
                else:
                    self.direction = degrees(atan(1 / self.slope)) + 180
            else:
                if self.go_right:
                    self.direction = degrees(atan(-self.slope)) + 90
                else:
                    self.direction = degrees(atan(-self.slope)) + 270

        self.direction = self.direction % 360

    def is_in_range(self, x: float, y: float) -> bool:
        """ Vérifie que x soit bien sur la ligne """
        if self.start is None:  # Droite
            return True

        if self.slope is None: # Vertical
            if self.end is None:    # Demi-droite
                if self.go_right:
                    if self.start.y < y:
                        return True
                else:
                    if y < self.start.y:
                        return True

            else:                   # Segment
                if self.go_right:
                    if self.start.y < y < self.end.y:
                        return True
                else:
                    if  self.end.y < y < self.start.y:
                        return True

        else:
            if self.end is None:    # Demi-droite
                if self.go_right:
                    if self.start.x < x:
                        return True
                else:
                    if x < self.start.x:
                        return True

            else:                   # Segment
                if self.go_right:
                    if self.start.x < x < self.end.x:
                        return True
                else:
                    if self.end.x < x < self.start.x:
                        return True

        return False

    def get_collision_with_line(self, line: "Line") -> Point | None:
        """ Trouve le point d'intersection entre 2 lignes s'il existe """
        if self.slope == line.slope: # Droites parallèles
            return None

        if self.slope is None: # Droite 1 est verticale
            x = self.y_intercept
            y = line.slope * x + line.y_intercept
        elif line.slope is None: # Droite 2 est verticale
            x = line.y_intercept
            y = self.slope * x + self.y_intercept
        else:
            #     m1x + p1 = m2x + p2
            # ↔ p1 — p2 = m2*x — m1*x
            # ↔ p1 — p2 = (m2 — m1) * x
            # ↔ (p1 — p2) / (m2 — m1) = x      (m2-m1 différent de zéro grâce à la condition car m2 différent de m1)
            x = (self.y_intercept - line.y_intercept) / (line.slope - self.slope)
            y = self.slope * x + self.y_intercept

        if self.is_in_range(x, y) and line.is_in_range(x, y):
            return Point(x, y)
        return None

    def set_slope_from_direction(self, direction: float) -> None:
        """ Trouve le coefficient directeur de la droite en fonction d'un direction
        Précondition: direction >= 0 """
        assert direction >= 0
        direction = round(direction, 2)

        if 0 <= direction < 180:
            self.go_right = True # En bas considéré à droite
        else:
            self.go_right = False # En haut considéré à gauche

        match direction:
            case direction if 0 < direction < 90 or 180 < direction < 270:
                self.slope = 1 / tan(radians(direction % 90))
            case direction if 90 < direction < 180 or 270 < direction < 360:
                self.slope = -tan(radians(direction % 90))
            case 90 | 270:
                self.slope = 0
            case 0 | 180:
                self.slope = None

    def set_equation_from_direction_and_point(self, direction: float, point: Point, is_ray = False) -> None:
        """ Trouve l'équation de droite en fonction de la position d'un direction et d'un point lui appartenant """
        self.set_slope_from_direction(direction)
        self.direction = direction % 360

        if self.slope is not None:
            self.y_intercept = point.y - (self.slope * point.x)
        else:
            self.y_intercept = point.x

        # Si is_ray est vrai, change start en point
        if is_ray:
            self.start = point

    def set_equation_from_points(self, point1: Point, point2: Point, is_segment = False) -> None:
        """ Trouve l'équation de droite en fonction de la position de 2 points lui appartenant """
        if point1.x == point2.x: # Droite verticale
            self.slope = None
            self.y_intercept = point1.x
        else:
            self.slope = (point2.y - point1.y) / (point2.x - point1.x) # m = (y2 - y1) / (x2 - x1)
            self.y_intercept = point1.y - (self.slope * point1.x)

        if point1.x < point2.x:
            self.go_right = True
        elif point2.x < point1.x:
            self.go_right = False
        else: # Droite verticale
            if point1.y < point2.y:
                self.go_right = True # En bas considéré à droite
            else:
                self.go_right = False # En haut considéré à gauche
        
        if is_segment: # Si is_segment est vrai, change start et end en point1 et point2
            self.start = point1
            self.end = point2

        self.update_direction()

    def set_equation_from_slope_and_point(self, slope: float, point: Point) -> None:
        """ Trouve l'équation de droite en fonction de la position d'un direction et d'un point lui appartenant """
        self.slope = slope
        self.update_direction()

        if self.slope is not None:
            self.y_intercept = point.y - (self.slope * point.x)
        else:
            self.y_intercept = point.x


class Side(Line):
    """ Côté, réfléchissant ou non """
    def __init__(self, slope: float|None, y_intercept: float|None, go_right: bool, start=None, end=None) -> None:
        super().__init__(slope, y_intercept, go_right, start, end)
        self.reflective = False
        self.refractive = False
        self.ignore = False


class ArcOfACircle:
    """ Arc de cercle:
     - rayon
     - centre
     - intervalle direction """
    def __init__(self, radius: float, center: Point, start_direction: float, end_direction: float) -> None:
        self.radius = radius
        self.center = center
        self.start_direction = start_direction
        self.end_direction = end_direction

    def get_tangente_of_a_point(self, pointa: Point) -> Line | None:
        """ Trouve la tangente à un point du cercle
        Précondition: le point est sur l'arc """

        # Si A appartient à l'arc,
        # xa = r * cos(t) + x
        # ya = r * sin(t) + y
        # Avec t = direction du verteur OA,
        # x = xo et y = yo du centre O(xo, yo)
        oa = Line(None, None, True) # Line initialisée aléatoirement, pour ensuite appeler la méthode set_equation_from_points()
        oa.set_equation_from_points(self.center, pointa, True)
        t = oa.direction + 270

        if not (isclose(pointa.x, self.radius * cos(radians(t)) + self.center.x) \
        or isclose(pointa.y, self.radius * sin(radians(t)) + self.center.y) \
        or self.start_direction < t < self.end_direction):
            return None

        tangente = Line(None, None, True) # Line initialisée aléatoirement, pour ensuite appeler la méthode set_equation_from_slope_and_point()
        tangente.set_equation_from_slope_and_point(tan(radians(360-(t+90))), pointa)
        return tangente
