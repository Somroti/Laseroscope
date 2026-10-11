import os
import pygame

# Unité de mesure des blocs
U = 75

# Fenêtre
WIDTH, HEIGHT = 854, 480 # La fenetre commence petite pour pas prendre tout l'ecran
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("Laser Arcade")

# Chemin relatif
def relative_path(path: str) -> str:
    """ Chemin relatif à partir de l'emplacement de main.py """
    return os.path.join(os.path.dirname(os.path.dirname(__file__)), path)

# Dessin universel
def universal_drawing(coord: tuple, size: tuple, path, angle = 0) -> None:
    """ Dessin en fonction de la hauteur de l'écran:
    - pygame.transform.rotate(image, dir: int ou float) -> image        Tourne
    - pygame.transform.scale(image, size: tuple) -> image               Redimensionne
    - pygame.image.load(path).convert_alpha() -> image                  Charge l'image
    """
    screen.blit(pygame.transform.rotate(
                                        pygame.transform.scale(pygame.image.load(relative_path(path)).convert_alpha(),
                                                               (size[0] / 1000 * pygame.Surface.get_size(screen)[1],
                                                                size[1] / 1000 * pygame.Surface.get_size(screen)[1])),
                                        -angle),
                (coord[0] / 1000 * pygame.Surface.get_size(screen)[1],
                 coord[1] / 1000 * pygame.Surface.get_size(screen)[1]))

def draw_line(color, start_pos: tuple, end_pos: tuple, width = 1) -> None:
    """ Dessine un segment en fonction de la hauteur de l'écran """
    pygame.draw.line(screen,
                     color,
                     (start_pos[0] / 1000 * pygame.Surface.get_size(screen)[1],
                      start_pos[1] / 1000 * pygame.Surface.get_size(screen)[1]),
                     (end_pos[0] / 1000 * pygame.Surface.get_size(screen)[1],
                      end_pos[1] / 1000 * pygame.Surface.get_size(screen)[1]),
                     int(width))
