from math import tan, atan, radians, degrees

class Point:
    """ Point: 
    - coordonnées x et y
    """
    def __init__(self, x, y):
        self.x = x
        self.y = y

class Line:
    """ Droite, demi-droite ou segment:
    - coefficient directeur de la droite (m de y = mx+p). Si None, droite verticale
    - ordonnée à l'origine (p de y = mx+p).  Si droite verticale, valeur de x (equation de droite: x = p)
    - si la ligne va vers la droite ou non (en bas -> à droite et en haut -> pas à droite)
    - le point de départ, si demi-droite ou segment (x,y)
    - le point d'arrivée, si segment (x,y)
    """

    def __init__(self, slope, y_intercept, go_right: bool, start = None, end = None):
        self.slope = slope
        self.y_intercept = y_intercept
        self.go_right = go_right
        self.start = start
        self.end = end
        self.angle = 0
        self.update_angle()

    def update_angle(self):
        """ Met à jour l'angle de la ligne """
        if self.slope is None: # Vertical
            if self.go_right:
                self.angle = 0
            else:
                self.angle = 180

        elif self.slope == 0:  # Horizontal
            if self.go_right:
                self.angle = 90
            else:
                self.angle = 270

        else:
            if 0 < self.slope:
                if self.go_right:
                    self.angle = abs(degrees(atan(self.slope))) + 90
                else:
                    self.angle = abs(degrees(atan(self.slope))) + 270
            else:
                if self.go_right:
                    self.angle = 90 - abs(degrees(atan(self.slope)))
                else:
                    self.angle = 270 - abs(degrees(atan(self.slope)))

    def is_in_range(self, x, y):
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
                if self.start.y < y < self.end.y:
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
                if self.start.x < x < self.end.x:
                    return True

        return False

    def get_collision_with_line(self, line):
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
            # <=> p1 - p2 = m2*x - m1*x
            # <=> (p1 - p2) / (m2 - m1) = x
            x = (self.y_intercept - line.y_intercept) / (line.slope - self.slope)
            y = self.slope * x + self.y_intercept

        if self.is_in_range(x, y) and line.is_in_range(x, y):
            return Point(x, y)
        return None
        

    def set_slope_from_angle(self, angle):
        """ Trouve le coefficient directeur de la droite en fonction d'un angle """
        if 0 <= angle < 180:
            self.go_right = True # En bas considéré à droite
        else:
            self.go_right = False # En haut considéré à gauche

        match angle:
            case angle if 0 < angle < 90 or 180 < angle < 270 or 90 < angle < 180 or 270 < angle < 360:
                self.slope = 1 / tan(radians(angle))
            case 90 | 270:
                self.slope = 0
            case 0:
                self.slope = None
            case 180:
                self.slope = None

    def set_equation_from_angle_and_point(self, angle, point: Point, is_ray = False):
        """ Trouve l'équation de droite en fonction de la position d'un angle et d'un point lui appartenant """
        self.set_slope_from_angle(angle)
        self.angle = angle

        if self.slope is not None:
            self.y_intercept = point.y - (self.slope * point.x)
        else:
            self.y_intercept = point.x

        # Si is_ray est vrai, change start en point
        if is_ray:
            self.start = point

    def set_equation_from_points(self, point1: Point, point2: Point, is_segment = False):
        """ Trouve l'équation de droite en fonction de la position de 2 points lui appartenant """
        if point1.x == point2.x: # Droite verticale
            self.slope = None
            self.y_intercept = point1.x
        else:
            self.slope = (point2.y - point1.y) / (point2.x - point1.x) # m = (y2 - y1) / (x2 - x1)
            self.y_intercept = point1.y - (self.slope * point1.x)

        if point1.x < point2.x:
            self.go_right = True
            if is_segment: # Si is_segment est vrai, change start et end en point1 et point2
                self.start = point1
                self.end = point2
        elif point2.x < point1.x:
            self.go_right = False
            if is_segment: # Si is_segment est vrai, change start et end en point2 et point1
                self.start = point2
                self.end = point1
        else: # Droite verticale
            if point1.y < point2.y:
                self.go_right = True # En bas considéré à droite
                if is_segment: # Si is_segment est vrai, change start et end en point1 et point2
                    self.start = point1
                    self.end = point2
            else:
                self.go_right = False # En haut considéré à gauche
                if is_segment: # Si is_segment est vrai, change start et end en point2 et point1
                    self.start = point2
                    self.end = point1

        self.update_angle()

class Side(Line):
    def __init__(self, slope, y_intercept, go_right: bool, start=None, end=None):
        super().__init__(slope, y_intercept, go_right, start, end)
        self.reflective = False
        self.refractive = False
