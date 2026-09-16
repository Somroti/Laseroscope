import os
import pygame

# Unité de mesure des blocs
U = 75

# Fenêtre
WIDTH, HEIGHT = 854, 480 # La fenetre commence petite pour pas prendre tout l'ecran
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("Sheepism Studio")

# Chemin relatif
def relative_path(path: str):
    """ Chemin relatif à partir de l'emplacement de main.py """
    return os.path.join(os.path.dirname(os.path.dirname(__file__)), path)

# Dessin universel
def universal_drawing(coord: tuple, size: tuple, path):
    """ Dessin en fonction de la hauteur de l'écran """
    screen.blit(pygame.transform.scale(pygame.image.load(relative_path(path)).convert_alpha(),
                (size[0] / 1000 * pygame.Surface.get_size(screen)[1],
                 size[1] / 1000 * pygame.Surface.get_size(screen)[1])),
                (coord[0] / 1000 * pygame.Surface.get_size(screen)[1],
                 coord[1] / 1000 * pygame.Surface.get_size(screen)[1]))