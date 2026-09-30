from objects.misc import U, universal_drawing

# Grille
class Grid:
    """ Grille qui peut contenir des blocs:
    - largeur et hauteur sont en nombre de cases
    - la texture du fond de la grille, redimensionnée en fonction de sa taille et renseignée par son chemin relatif
    - le contenu de la grille. Il est possible de mettre 2 éléments sur la même case, mais le dernier défini sera au-dessus
    - la taille de la marge autour de la case, par défaut 0px
    - la taille des cases, par défaut 100px
    """
    def __init__(self, width, height, background_path: str, content: list, size = U, edge = 0):
        self.width = width
        self.height = height
        self.size = size
        self.content = content
        self.edge = edge
        self.background_path = background_path

    def draw(self):
        """Se dessine"""
        universal_drawing((0,0), (self.width * self.size, self.height * self.size), self.background_path)
