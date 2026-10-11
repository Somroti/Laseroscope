import os
import pygame

# Unité de mesure des blocs
U = 75

# Chemin relatif
def relative_path(path: str) -> str:
    """ Chemin relatif à partir de l'emplacement de main.py """
    return os.path.join(os.path.dirname(os.path.dirname(__file__)), path)

class Screen:
    """ L'écran, tout simplement """
    def __init__(self, width, height, background_path):
        self.width = width
        self.height = height
        self.background_path = background_path
        self.window = pygame.display.set_mode((self.width, self.height), pygame.RESIZABLE)
        pygame.display.set_caption("Laser Arcade")

    def universal_drawing(self, coord: tuple, size: tuple, path, angle = 0):
        """ Dessin en fonction de la hauteur de l'écran:
        - pygame.transform.rotate(image, dir: int ou float) -> image        Tourne
        - pygame.transform.scale(image, size: tuple) -> image               Redimensionne
        - pygame.image.load(path).convert_alpha() -> image                  Charge l'image
        """
        self.window.blit(pygame.transform.rotate(
                                            pygame.transform.scale(
                                                pygame.image.load(relative_path(path)).convert_alpha(),
                                                    (size[0] / 1000 * pygame.Surface.get_size(self.window)[1],
                                                        size[1] / 1000 * pygame.Surface.get_size(self.window)[1])),
                                            -angle),
                    (coord[0] / 1000 * pygame.Surface.get_size(self.window)[1],
                    coord[1] / 1000 * pygame.Surface.get_size(self.window)[1]))

    def draw_line(self, color, start_pos: tuple, end_pos: tuple, width = 1):
        """ Dessine un segment en fonction de la hauteur de l'écran """
        pygame.draw.line(self.window,
                        color,
                        (start_pos[0] / 1000 * pygame.Surface.get_size(self.window)[1],
                        start_pos[1] / 1000 * pygame.Surface.get_size(self.window)[1]),
                        (end_pos[0] / 1000 * pygame.Surface.get_size(self.window)[1],
                        end_pos[1] / 1000 * pygame.Surface.get_size(self.window)[1]),
                        int(width))

    def get_real_mouse_pos(self):
        """ Trouve la coordonnée du curseur interprétable par le programme """
        return (pygame.mouse.get_pos()[0] * 1000 / pygame.Surface.get_size(self.window)[1],
                pygame.mouse.get_pos()[1] * 1000 / pygame.Surface.get_size(self.window)[1])

    def draw(self):
        """ Se dessine (le fond) """
        self.universal_drawing((0, 0), (1800,1000), self.background_path)

# Fenêtre
# La fenetre commence petite pour pas prendre tout l'ecran
screen = Screen(854, 480, "assets/textures/fond.png")
