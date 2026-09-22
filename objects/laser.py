from math import cos, sin
from objects.misc import U, universal_drawing, get_screen_size

# Laser
class Laser:
    """Point du laser:
    - coordonnées
    - taille en fonction de la grille
    - texture renseignée avec son chemin relatif
    - direction en degrés (0 = vers le bas)
    """
    def __init__(self, coord: tuple, texture_path: str, dir, size = U/8):
        self.x = coord[0] # grid x
        self.y = coord[1] # grid y
        self.size = size
        self.texture_path = texture_path
        self.dir = dir

    def draw(self):
        """Se dessine"""
        universal_drawing((self.x , self.y), (self.size, self.size), self.texture_path, self.dir)

    def forward(self):
        """Avance, ce qui donne une impression de laser, s'il y a une multitude de points"""
        if self.dir < 180:
            self.x += cos((90-self.dir)/57.2958) * 10
            self.y += sin((90-self.dir)/57.2958) * 10
        else:
            self.x -= cos((270-self.dir)/57.2958) * 10
            self.y -= sin((270-self.dir)/57.2958) * 10

    def test_remove(self, list):
        """Vérifie si le laser sort de l'écran. Renvoie la liste de points de laser sans le point, s'il est sorti."""
        width, height = get_screen_size()
        if not(0 < self.x / 1000 * height < width) or not(0 < self.y / 1000 * height < height):
            list.remove(self)
        return list
