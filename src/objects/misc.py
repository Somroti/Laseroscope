""" Divers """
import os
import pygame
from objects.line import Point

# Unité de mesure des blocs
U = 75

# Chemin relatif
def to_absolute_path(path: str) -> str:
    """ Convertit le chemin relatif à partir de l'emplacement de main.py en chemin absolu """
    return os.path.join(os.path.dirname(os.path.dirname(__file__)), path)

def barycentric_formula(pa: Point, pb: Point, pc: Point, pd: Point) -> list:
    """ Applique la formule et renvoie a, b, c"""
    try:
        denominator = ((pb.y - pc.y) * (pa.x - pc.x) +
                       (pc.x - pb.x) * (pa.y - pc.y))
        a = ((pb.y - pc.y) * (pd.x - pc.x) +
             (pc.x - pb.x) * (pd.y - pc.y)) / denominator
        b = ((pc.y - pa.y) * (pd.x - pc.x) +
             (pa.x - pc.x) * (pd.y - pc.y)) / denominator
        c = 1 - a - b
        return [a, b, c]
    except ZeroDivisionError:
        return [-1, -1, -1]  # return false

class Color:
    """ Couleur prédéfinie """
    BLACK = (0,0,0)
    WHITE = (255,255,255)

    RED = (255,0,0)
    GREEN = (0,255,0)
    BLUE = (0,0,255)

    YELLOW = (255,255,0)
    CYAN = (0,255,255)
    MAGENTA = (255,0,255)

    dict = pygame.colordict.THECOLORS

class Screen:
    """ L'écran, tout simplement """
    def __init__(self, width, height, background_path) -> None:
        self.width = width
        self.height = height
        self.background_path = background_path
        self.window = pygame.display.set_mode((self.width, self.height), pygame.RESIZABLE)
        self.image = pygame.image.load(to_absolute_path(self.background_path)).convert_alpha()
        pygame.display.set_caption("Laseroscope")

    def update_size(self):
        """ Actualise la taille de la fenêtre """
        self.width = pygame.Surface.get_size(self.window)[0]
        self.height = pygame.Surface.get_size(self.window)[1]

    def universal_drawing(self, coord: tuple[float,float], size: tuple,
                          path, angle: float = 0):
        """ Dessin en fonction de la hauteur de l'écran:
        - pygame.transform.rotate(image, dir: int ou float) -> image        Tourne
        - pygame.transform.scale(image, size: tuple) -> image               Redimensionne
        - pygame.image.load(path).convert_alpha() -> image                  Charge l'image
        """
        self.window.blit(
            pygame.transform.rotate(
                pygame.transform.scale(
                    path,
                    (size[0] / 1618 * (self.height * 1.618),
                    size[1] / 1000 * self.height)),
                angle),
            (coord[0] / 1618 * (self.height * 1.618) + ((self.width - (self.height * 1.618)) / 2),
             coord[1] / 1000 * self.height))

    def draw_line(self, color: tuple[int,int,int], start_pos: tuple[float,float],
                  end_pos: tuple[float,float], width = 2):
        """ Dessine un segment en fonction de la hauteur de l'écran """
        pygame.draw.line(
            self.window,
            color,
            (start_pos[0] / 1618 * (self.height * 1.618) + ((self.width - (self.height * 1.618)) / 2),
             start_pos[1] / 1000 * self.height),
            (end_pos[0] / 1618 * (self.height * 1.618) + ((self.width - (self.height * 1.618)) / 2),
             end_pos[1] / 1000 * self.height),
            int(width))

    def get_real_mouse_pos(self):
        """ Trouve la coordonnée du curseur interprétable par le programme """
        return ((pygame.mouse.get_pos()[0] - ((self.width - (self.height * 1.618)) / 2)) * 1618 / (self.height * 1.618),
                pygame.mouse.get_pos()[1] * 1000 / self.height)

    def draw(self):
        """ Se dessine (le fond) """
        self.universal_drawing((0, 0), (1618, 1000), self.image)

    def draw_borders(self):
        """ Colore les bordures en noir pour forcer le format "rectangle d'or" """
        pygame.draw.rect(self.window, (0,0,0), pygame.Rect((0, 0), (((self.width - (self.height * 1.618)) / 2),
                                                                    self.height)))
        pygame.draw.rect(self.window, (0,0,0), pygame.Rect((self.width - ((self.width - (self.height * 1.618))
                                                                          / 2) - 0.001 * self.height, 0),
                                                           (((self.width - (self.height * 1.618)) / 2) +
                                                            0.002 * self.height, self.height)))

# Fenêtre
# La fenetre commence petite pour pas prendre tout l'ecran
screen = Screen(854, 480, "assets/textures/fond.png")
