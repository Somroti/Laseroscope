""" L'aspect purement géométrique: les points et les lignes """
from math import cos, sin, tan, atan, radians, degrees, isclose, sqrt
from objects.misc import is_direction_superior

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
        direction = round(direction % 360, 2)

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

    def is_in_range(self, x: float, y: float) -> bool:
        """ Vérifie que x et y sont sur cet arc de cercle """
        oa = Line(None, None, True) # Line initialisée aléatoirement, pour ensuite appeler la méthode set_equation_from_points()
        oa.set_equation_from_points(self.center, Point(x,y))
        return not (oa.direction - self.start_direction) % 360 <= (self.end_direction - self.start_direction) % 360

    def get_collision_with_line(self, line: Line) -> list[Point] | None:
        """ Trouve le point d'intersection entre l'arc et la ligne s'il existe """
        # Équation de cercle (x - a)² + (y - b)² = r²
        # Équation de droite y = mx + p droite non verticale
        # Donc (x - a)² + (mx + p - b)² = r²
        # x² - 2xa + a² + (mx)² + 2mx(p - b) + (p - b)² = r²
        # (1 + m²)x² - (2a + 2m(p - b))x + a² + (p - b)² - r² = 0           ax² + bx + c
        # delta = (-(2a + 2m(p - b)))² - 4 * (1 + m²) * (a² + (p - b)² - r²)
        # On a alors x (résolution d'un équation polynôme du second degré)
        #
        # Droite verticale:
        # x = p
        # Donc (p - a)² + (y - b)² = r²
        # p² - 2pa + a² + y² - 2yb + b² - r² = 0
        # y² - 2yb - 2pa + a² + b² - r² + p² = 0          ay² + by + c
        # delta = (-2b)² - 4*1*(-2pa + a² + b² - r² + p²)
        # On a alors y (résolution d'un équation polynôme du second degré)
        if line.slope is not None:
            a, b, c = (1 + line.slope**2), -2*self.center.x + 2*line.slope*(line.y_intercept - self.center.y), (self.center.x**2 + (line.y_intercept - self.center.y)**2 - self.radius**2)
            delta = b**2 - 4*a*c

            if delta < 0:
                return None
            if delta == 0:
                x = -b/(2*a)
                y = line.slope*x + line.y_intercept
                if self.is_in_range(x, y) and line.is_in_range(x, y):
                    return [Point(x, y)]
                return None
            x1 = (-b - sqrt(delta)) / (2*a)
            y1 = line.slope*x1 + line.y_intercept
            x2 = (-b + sqrt(delta)) / (2*a)
            y2 = line.slope*x2 + line.y_intercept
        else:
            a, b, c = 1, -2*self.center.y, (-2*line.y_intercept*self.center.x + self.center.x**2 + self.center.y**2 - self.radius**2 + line.y_intercept**2)
            delta = b**2 - 4*a*c
            if delta < 0:
                return None
            if delta == 0:
                y = -b / (2*a)
                x = line.y_intercept
                if self.is_in_range(x, y) and line.is_in_range(x, y):
                    return [Point(x, y)]
                return None
            y1 = (-b - sqrt(delta)) / (2*a)
            x1 = line.y_intercept
            y2 = (-b + sqrt(delta)) / (2*a)
            x2 = line.y_intercept

        returned_list = []
        if self.is_in_range(x1, y1) and line.is_in_range(x1, y1):
            returned_list.append(Point(x1,y1))
        if self.is_in_range(x2, y2) and line.is_in_range(x2, y2):
            returned_list.append(Point(x2,y2))
        if len(returned_list) == 0:
            returned_list = None
        return returned_list

    def set_equation_from_points(self, pointa: Point, pointb: Point, radius: float, is_concave: bool) -> None | bool:
        """ Trouve l'équation à partir de deux points et d'un sens
        Précondition: r >= AB/2 et A != B"""
        if radius < sqrt((pointb.y - pointa.y)**2 + (pointb.x - pointa.x)**2)/2 \
        or pointa == pointb:
            return False
        # Équation de cercle (x - a)² + (y - b)² = r² donc x² + y² - 2ax - 2by + c = 0
        # Avec c = a² + b² - r²
        # O est le centre du cercle
        # Pour le trouver il faut prendre l'une des intersections entre les cercles de centre A et B, qui sont des points du cercle de centre O
        # Alors il faut résoudre :
        # x² + y² - 2a1x - 2b1y + c1 = x² + y² - 2a2x - 2b2y + c2
        # x² + y² - 2a1x - 2b1y + c1 - (x² + y² - 2a2x - 2b2y + c2) = 0
        # 2a2x - 2a1x + 2b2y - 2b1y + c1 - c2 = 0
        # 2x(a2 - a1) + 2y(b2 - b1) + c1 - c2 = 0
        # 2x(a2 - a1) = -2y(b2 - b1) - c1 + c2
        # 2x = (-2y(b2 - b1) - c1 + c2) / (a2 - a1)                       ((a2 - a1) != 0)*
        # x = (-2y(b2 - b1) - c1 + c2) / 2(a2 - a1)
        # On remplace:
        # ((-2y(b2 - b1) - c1 + c2) / 2(a2 - a1)) - a1)² + (y - b1)² = r²
        # ((-2y(b2 - b1) - c1 + c2 - 2a1(a2 - a1) / 2(a2 - a1)))² + (y - b1)² = r²
        # On pose X1 = 2(a2 - a1) -> Dénominateur
        #         X2 = -2(b2 - b1)
        #         X3 = - c1 + c2 - 2a1(a2 - a1)
        # Alors on a :
        # ((X2y + X3) / X1)² + (y - b1)² = r²
        # (X2y + X3)² + X1²(y - b1)² = X1²r²
        # (X2y + X3)² + X1²(y - b1)² - X1²r² = 0                      (a+b)²
        # X2²y² + 2X2X3y + X3² + X1²(y - b1)² - X1²r² = 0             a² + 2ab + b²
        # X2²y² + 2X2X3y + X3² + X1²(y² - 2yb1 + b1²) - X1²r² = 0      (a-b)²
        # X2²y² + 2X2X3y + X3² + X1²y² - 2X1²yb1 + X1²b1² - X1²r² = 0  a² - 2ab + b²
        # X2²y² + X1²y² + 2X2X3y - 2X1²yb1 + X3² + X1²b1² - X1²r² = 0
        # (X2² + X1²)y² + (2X2X3 - 2X1²b1)y + X3² + X1²(b1² - r²) = 0  ay² + by + c
        # delta = b² - 4ac
        # delta = (2X2X3 - 2X1²b1)² - 4 * (X2² + X1²) * (X3² + X1²(b1² - r²))
        # On alors y (résolution d'un équation polynôme du second degré)
        # On peut déterminer x.

        # * Si a2 - a1 = 0,
        # Alors on a:
        # 2x(a2 - a1) = -2y(b2 - b1) - c1 + c2
        # 0 = -2y(b2 - b1) - c1 + c2
        # -2y(b2 - b1) = c1 - c2
        # y = (c1 - c2) / (-2(b2 - b1))                                     (b2 != b1 car 2 points différents)
        # Alors (x - a1)² + ((c1 - c2) / (-2(b2 - b1)) - b1)² = r²
        # (x - a1)² = r² - ((c1 - c2) / (-2(b2 - b1)) - b1)²
        # x - a1 = sqrt(r² - ((c1 - c2) / (-2(b2 - b1)) - b1)²)
        # x = a1 +ou- sqrt(r² - ((c1 - c2) / (-2(b2 - b1)) - b1)²)

        choose_center = False
        a1, b1, a2, b2 = pointa.x, pointa.y, pointb.x, pointb.y
        c1 = a1 ** 2 + b1 ** 2 - radius ** 2
        c2 = a2 ** 2 + b2 ** 2 - radius ** 2
        X1 = 2 * (a2 - a1)
        X2 = -2 * (b2 - b1)
        X3 = - c1 + c2 - 2*a1 * (a2 - a1)
        if X1 != 0:
            a, b, c = (X2**2 + X1**2), (2*X2*X3 - 2*X1**2*b1), (X3**2 + X1**2*(b1**2 - radius**2))
            delta = b**2 - 4 * a * c

            if delta < 0:
                return False
            if delta == 0:
                yo = -b / (2*a)
                xo = (-2*yo*(b2 - b1) - c1 + c2) / X1
                self.center = Point(xo, yo)
            elif delta > 0:
                yo1 = (-b - sqrt(delta)) / (2*a)
                xo1 = (-2*yo1*(b2 - b1) - c1 + c2) / X1
                yo2 = (-b + sqrt(delta)) / (2*a)
                xo2 = (-2*yo2*(b2 - b1) - c1 + c2) / X1
                choose_center = True
        else:
            if b1 == b2:
                return False
            yo1 = (c1 - c2) / (-2*(b2 - b1))
            yo2 = yo1
            if radius**2 - ((c1 - c2) / (-2*(b2 - b1)) - b1)**2 < 0:
                return False
            xo1 = a1 + sqrt(radius**2 - ((c1 - c2) / (-2*(b2 - b1)) - b1)**2)
            xo2 = a1 - sqrt(radius**2 - ((c1 - c2) / (-2*(b2 - b1)) - b1)**2)
            choose_center = True

        if choose_center:
            ab = Line(None, None, True) # Line initialisée aléatoirement, pour ensuite appeler la méthode set_equation_from_points()
            ab.set_equation_from_points(pointa, pointb)
            ao1 = Line(None, None, True) # Line initialisée aléatoirement, pour ensuite appeler la méthode set_equation_from_points()
            ao1.set_equation_from_points(pointa, Point(xo1, yo1))
            if is_direction_superior(ab.direction, ao1.direction):
                if is_concave:
                    self.center = Point(xo2, yo2)
                else:
                    self.center = Point(xo1, yo1)
            else:
                if is_concave:
                    self.center = Point(xo1, yo1)
                else:
                    self.center = Point(xo2, yo2)

        self.radius = radius
        oa = Line(None, None, True) # Line initialisée aléatoirement, pour ensuite appeler la méthode set_equation_from_points()
        oa.set_equation_from_points(self.center, pointa)
        self.start_direction = oa.direction
        ob = Line(None, None, True) # Line initialisée aléatoirement, pour ensuite appeler la méthode set_equation_from_points()
        ob.set_equation_from_points(self.center, pointb)
        self.end_direction = ob.direction


class LineSide(Line):
    """ Côté ligne, réfléchissant ou non """
    def __init__(self, slope: float|None, y_intercept: float|None, go_right: bool, start=None, end=None) -> None:
        super().__init__(slope, y_intercept, go_right, start, end)
        self.reflective = False
        self.refractive = False
        self.ignore = False


class ArcSide(ArcOfACircle):
    """ Côté arc, réfléchissant ou non """
    def __init__(self, radius: float, center: Point, start_direction: float, end_direction: float) -> None:
        super().__init__(radius, center, start_direction, end_direction)
        self.reflective = False
        self.refractive = False
        self.ignore = False

    def get_tangente_of_a_point(self, pointa: Point) -> Line | None:
        """ Trouve la tangente à un point du cercle """

        oa = Line(None, None, True) # Line initialisée aléatoirement, pour ensuite appeler la méthode set_equation_from_points()
        oa.set_equation_from_points(self.center, pointa, True)
        t = (360 - (oa.direction + 90) % 360) % 360
        a = pointa.x - self.center.x
        b = pointa.y - self.center.y
        c = -(a * pointa.x + b * pointa.y)
        if b != 0:
            m = -a / b
            p = -c / b
            tangente = LineSide(m, p, True)
        else:
            tangente = LineSide(None, -c / a, True)
        tangente.reflective = self.reflective
        tangente.refractive = self.refractive
        tangente.ignore = self.ignore
        return tangente
