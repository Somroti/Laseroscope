import pygame
from objects.functions import relative_path

# Bloc
class Block:
    """ Bloc dans la grille:
    - coordonnées PAR RAPPORT à la grille
    - taille en fonction de la grille
    - texture renseignée avec son chemin relatif
    """
    def __init__(self, coord: tuple, texture_path: str, size = 75):
        self.gx = coord[0] # grid x
        self.gy = coord[1] # grid y
        self.size = size
        self.texture = pygame.transform.scale(pygame.image.load(relative_path(texture_path)).convert_alpha(), (self.size, self.size))