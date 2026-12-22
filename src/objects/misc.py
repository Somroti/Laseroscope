""" Divers """
import os
import pygame
from objects.geometry import Point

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

def is_direction_superior(dir1: float, dir2: float) -> bool:
    """ Compare les directions de base 360 
    Précondition: dir1 et dir2 entre 0 et 360 (0 inclu) """
    if isinstance(dir1, float):
        dir1 = int(round(dir1)) % 360
    if isinstance(dir2, float):
        dir2 = int(round(dir2)) % 360
    assert 0 <= dir1 < 360, dir1
    assert 0 <= dir2 < 360, dir2

    if (dir1 + 180) % 360 > dir1:
        if dir1 < dir2 < (dir1 + 180) % 360:
            return False
        else:
            return True
    else:
        if dir1 < dir2 <= 360 or 0 <= dir2 < (dir1 + 180) % 360:
            return False
        else:
            return True


class Color:
    """ Couleurs prédéfinies """

    RED = {"rgb": (255,0,0),
           "wavelength": 6.4e-7,
           "name": "RED"}
    GREEN = {"rgb": (0,255,0),
             "wavelength": 5.3e-7,
             "name": "GREEN"}
    BLUE = {"rgb": (0,0,255),
            "wavelength": 4.6e-7,
            "name": "BLUE"}
    CYAN = {"rgb": (0, 255, 255),
            "wavelength": 4.7e-7,
            "name": "CYAN"}
    YELLOW = {"rgb": (255,255,0),
              "wavelength": 5.8e-7,
              "name": "YELLOW"}
    INDIGO = {"rgb": (60, 0, 255),
              "wavelength": 4.3e-7,
              "name": "INDIGO"}
    MAGENTA = {"rgb": (255, 0, 255),
              "wavelength": 4.0e-7,
              "name": "MAGENTA"}
    ORANGE = {"rgb": (255, 119, 0),
              "wavelength": 6.0e-7,
              "name": "ORANGE"}
    COLORLIST = [RED, GREEN, BLUE, CYAN, YELLOW, INDIGO, MAGENTA, ORANGE]

    dict = pygame.colordict.THECOLORS

class Screen:
    """ L'écran, tout simplement """
    def __init__(self, width: int, height: int,
                 background_path: str, grid_path: str) -> None:
        self.width = width
        self.height = height
        self.background_path = background_path
        self.window = pygame.display.set_mode((self.width, self.height), pygame.RESIZABLE | pygame.DOUBLEBUF)
        self.window.set_alpha(None)
        self.background_image = pygame.image.load(to_absolute_path(self.background_path)).convert_alpha()
        pygame.display.set_caption("Laseroscope")
        self.icon = pygame.image.load(to_absolute_path("assets/textures/logo.png"))
        pygame.display.set_icon(self.icon)

        # Surface laser
        self.laser_image = pygame.Surface((1618, 1000), pygame.SRCALPHA)

        # Grille
        self.grid = pygame.image.load(to_absolute_path(grid_path)).convert_alpha()

        self.block_list = []
        self.laser_list = []
        self.button_list = []
        self.ui_list = []
        self.text_list = []
        self.activated_trigger_list = [0] # Trigger 0 = TOUJOURS ACTIVÉ
        self.overlay = None
        self.guy = None

        self.main_level_list = []
        self.created_level_list = []
        self.current_screen = "main_menu"
        self.current_level = None
        self.index_current_room = 0
        self.current_room = None

        self.drpc = None

        self.update_surfaces()

    def update_size(self):
        """ Actualise la taille de la fenêtre """
        self.width = pygame.Surface.get_size(self.window)[0]
        self.height = pygame.Surface.get_size(self.window)[1]

    def universal_drawing(self, coord: tuple[float,float], image: pygame.Surface) -> None:
        """ Dessin en fonction de la hauteur de l'écran:
        - pygame.transform.rotate(image, dir: int ou float) -> image        Tourne
        - pygame.transform.scale(image, size: tuple) -> image               Redimensionne
        """
        self.window.blit(
            image,
            (coord[0] / 1618 * (self.height * 1.618) + ((self.width - (self.height * 1.618)) / 2),
             coord[1] / 1000 * self.height))
             
    def get_surface(self, size: tuple, image: pygame.Surface,
                        direction: float = 0, antialiasing=True) -> pygame.Surface:
        """ Renvoie la surface à garder en mémoire, qui est redimensionnée et tournée correctement """
        if antialiasing:
            return pygame.transform.rotate(
                    pygame.transform.smoothscale(
                        image,
                        (size[0] / 1618 * (self.height * 1.618),
                        size[1] / 1000 * self.height)),
                    direction)
        return pygame.transform.rotate(
            pygame.transform.scale(
                image,
                (size[0] / 1618 * (self.height * 1.618),
                 size[1] / 1000 * self.height)),
            direction)
            

    def draw_line(self, color: tuple[int,int,int], start_pos: tuple[float,float],
                  end_pos: tuple[float,float], opacity: int = 255, width = 3):
        """ Dessine un segment en fonction de la hauteur de l'écran """
        
        pygame.draw.line(
            self.laser_image,
            (color[0], color[1], color[2], int(opacity)),
            (start_pos[0],
             start_pos[1]),
            (end_pos[0],
             end_pos[1]),
            int(width))
            
    def update_surfaces(self) -> None:
        """ Met à jour les surfaces en mémoire (fond, grille et lasers) """
        self.background_surf = self.get_surface((1618, 1000), self.background_image, antialiasing=False)
        self.grid_surf = self.get_surface((1618, 1000), self.grid, antialiasing=False)
        self.laser_surf = self.get_surface((1618, 1000), self.laser_image, antialiasing=False)

    def set_background(self, new_background_path: str) -> None:
        """ Change le fond """
        self.background_image = pygame.image.load(to_absolute_path(new_background_path)).convert_alpha()
        self.update_surfaces()

    def set_caption(self, caption: str | None = None) -> None:
        """ Change le nom de la fenêtre """
        if caption is None:
            pygame.display.set_caption("Laseroscope")
            if self.drpc is not None:
                self.drpc.state = "Main menu"
        else:
            pygame.display.set_caption("Laseroscope - " + caption)
            if self.drpc is not None:
                self.drpc.state = caption
        if self.drpc is not None:
            self.drpc.update()

    def get_real_mouse_pos(self, placing_help=False):
        """ Trouve la coordonnée du curseur interprétable par le programme """
        if not placing_help:
            return (round((pygame.mouse.get_pos()[0] - ((self.width - (self.height * 1.618)) / 2)) * 1618 / (self.height * 1.618), 2),
                    round(pygame.mouse.get_pos()[1] * 1000 / self.height, 2))
        return (round(
            (pygame.mouse.get_pos()[0] - ((self.width - (self.height * 1.618)) / 2)) * 1618 / (self.height * 1.618), -2),
                round(pygame.mouse.get_pos()[1] * 1000 / self.height, -2))

    def update_zone_surfaces(self) -> None:
        """ Met à jour les surfaces en mémoire des éléments """
        for block in self.block_list:
            block.update_surface()
        for button in self.button_list:
            button.update_surface()
        for ui in self.ui_list:
            ui.update_surface()
        for text in self.text_list:
            text.update_surface()
        self.overlay.update_surface()
        self.guy.update_surface()

    def change_current_screen(self, new_screen: str, new_ui_list: list[UI],
                            new_button_list: list[Button], new_text_list: list[Text]|None = None, new_level: Level | None = None, new_background_path:str|None=None) -> None:
        """ Change l'écran et le niveau chargé """
        if new_text_list is None:
            new_text_list = []

        if new_level is not None:
            self.current_level = new_level
            self.current_level.load()
            self.current_room = self.current_level.room_list[0]
            self.index_current_room = 0
            self.block_list = self.current_room.block_list
            self.set_background(self.current_level.room_list[0].background_path)
        else:
            self.current_level = None
            self.current_room = None
            self.block_list = []

        if new_background_path is not None:
            self.set_background(new_background_path)

        self.current_screen = new_screen

        self.ui_list = new_ui_list[:]
        self.button_list = new_button_list[:]
        self.text_list = new_text_list[:]
        self.update_zone_surfaces()

    def draw(self):
        """ Se dessine (le fond) """
        self.universal_drawing((0, 0), self.background_surf)
    
    def reset_surface(self):
        """ Vide la surface sur laquelle sont les lasers """
        self.laser_image = pygame.Surface((1618, 1000), pygame.SRCALPHA)
        
    def draw_lasers(self):
        """ Dessine la surface sur laquelle sont les lasers (donc dessine les lasers aussi)"""
        self.universal_drawing((0, 0), self.laser_surf)

    def draw_grid(self):
        """ Dessine la grille """
        self.universal_drawing((0,0), self.grid_surf)
        
    def draw_borders(self):
        """ Colore les bordures en noir pour forcer le format "rectdirection d'or" """
        pygame.draw.rect(self.window, (0,0,0), pygame.Rect((0, 0), (((self.width - (self.height * 1.618)) / 2),
                                                                    self.height)))
        pygame.draw.rect(self.window, (0,0,0), pygame.Rect((self.width - ((self.width - (self.height * 1.618))
                                                                          / 2) - 0.001 * self.height, 0),
                                                           (((self.width - (self.height * 1.618)) / 2) +
                                                            0.002 * self.height, self.height)))

# Fenêtre
# La fenêtre commence petite pour ne pas prendre tout l'écran
screen = Screen(854, 480, "assets/textures/main_menu_background.png", "assets/textures/grid.png")