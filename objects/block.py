from objects.misc import U, universal_drawing

# Bloc
class Block:
    """ Bloc dans la grille:
    - coordonnées PAR RAPPORT à la grille
    - taille en fonction de la grille
    - texture renseignée avec son chemin relatif
    """
    def __init__(self, coord: tuple, texture_path: str, size = U):
        self.gx = coord[0] # grid x
        self.gy = coord[1] # grid y
        self.size = size
        self.texture_path = texture_path

    def draw(self):
        """Se dessine"""
        universal_drawing((self.gx * U, self.gy * U), (self.size, self.size), self.texture_path)