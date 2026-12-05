""" La liste de blocs du jeu """
import pygame
from math import cos, sin, radians
from objects.block import Block
from objects.geometry import Point, ArcSide, LineSide
from objects.misc import to_absolute_path, screen

# Bloc Plein
class PlainBlock(Block):
    """ Bloc plein / mur simple """
    def __init__(self, coord: tuple[float,float], direction: float, can_be_rotated = False, line_direction: float|None = None):
        super().__init__(coord, direction,"assets/textures/plain_block.png", (128, 128), can_be_rotated, line_direction)
        self.type = "PlainBlock"

# Bloc de milieu
class OpticalMedium(Block):
    """ Milieu optique différent de l'air """
    def __init__(self, coord: tuple[float, float], direction: float, size: tuple,
                 rgb_color: tuple[int,int,int],
                 cauchys_coefficients: tuple[float, float], blocked_colors: list[dict], can_be_rotated = False, line_direction: float|None = None) -> None:
        super().__init__(coord, direction, "assets/textures/optical_medium.png", size, can_be_rotated, line_direction, antialiased=False)

        self.rgb_color = rgb_color
        self.type = "OpticalMedium"
        assert isinstance(blocked_colors, list)
        self.blocked_colors = blocked_colors

        # Texture dynamique
        image = pygame.transform.scale(pygame.image.load(to_absolute_path(self.texture_path)).convert_alpha(), (150, 150))
        image_pixels = pygame.PixelArray(image)
        image_pixels.replace((255,0,0), pygame.Color(self.rgb_color))
        image_pixels.replace((0,255,0), pygame.Color(self.rgb_color) + pygame.Color(25,25,25))
        image_pixels.replace((0,0,255), pygame.Color(self.rgb_color) + pygame.Color(50,50,50))
        del image_pixels

        self.image = pygame.Surface((self.a, self.b), pygame.SRCALPHA)
        for line in range(self.a // 150 + 1):
            for column in range(self.b // 150 + 1):
                self.image.blit(image, (line * 150, column * 150))

        self.image.set_alpha(128)
        self.update_surface()

        # Coefficients A et B de la loi de Cauchy simplifiée
        self.cauchys_coefficients = cauchys_coefficients

        self.sideab.reflective = True
        self.sidebc.reflective = True
        self.sidecd.reflective = True
        self.sideda.reflective = True

        self.sideab.refractive = True
        self.sidebc.refractive = True
        self.sidecd.refractive = True
        self.sideda.refractive = True

    def get_refraction_index(self, wavelength):
        """ Renvoie l'indice de réfraction du milieu à partir de la longueur d'onde de la lumière """
        return self.cauchys_coefficients[0] + (self.cauchys_coefficients[1] / (wavelength ** 2))

    def is_color_blocked(self, color_to_test: dict) -> bool:
        """ Vérifie si la couleur est bloquée par le milieu """
        for color in self.blocked_colors:
            if color["name"] == color_to_test["name"]:
                return True
        return False

    def set_size_and_colors(self, new_size: tuple[int, int], new_rgb_color: tuple[int,int,int]) -> None:
        """ Change la taille et change la texture car dynamique """
        self.a, self.b = new_size
        self.rgb_color = new_rgb_color

        # Texture dynamique
        image = pygame.transform.scale(pygame.image.load(to_absolute_path(self.texture_path)).convert_alpha(), (150, 150))
        image_pixels = pygame.PixelArray(image)
        image_pixels.replace((255,0,0), pygame.Color(self.rgb_color))
        image_pixels.replace((0,255,0), pygame.Color(self.rgb_color) + pygame.Color(25,25,25))
        image_pixels.replace((0,0,255), pygame.Color(self.rgb_color) + pygame.Color(50,50,50))
        del image_pixels

        self.image = pygame.Surface((self.a, self.b), pygame.SRCALPHA)
        for line in range(self.a // 150 + 1):
            for column in range(self.b // 150 + 1):
                self.image.blit(image, (line * 150, column * 150))

        self.image.set_alpha(128)

class Lens(OpticalMedium):
    """ Lentille """
    def __init__(self, coord: tuple[float, float], direction: float, size: tuple, rgb_color: tuple[int, int, int], cauchys_coefficients: tuple[float, float], blocked_colors: list[dict], radii: tuple[float,float], can_be_rotated=False, line_direction: float | None = None) -> None:
        self.radius1, self.radius2 = radii
        assert self.radius1 != 0 and self.radius2 != 0

        if self.radius1 < 0:
            self.is_concave1 = True
        else:
            self.is_concave1 = False
        if self.radius2 < 0:
            self.is_concave2 = True
        else:
            self.is_concave2 = False
        self.radius1, self.radius2 = abs(self.radius1), abs(self.radius2)

        super().__init__(coord, direction, size, rgb_color, cauchys_coefficients, blocked_colors, can_be_rotated, line_direction)
        self.type = "Lens"

    def set_sides(self) -> None:
        """ Trouve les côtés de la lentille """
        if self.sides is None:
            self.sideab = LineSide(None, None, True)
            self.sidebc = ArcSide(None, None, None, None)
            self.sidecd = LineSide(None, None, True)
            self.sideda = ArcSide(None, None, None, None)
            
        self.sideab.set_equation_from_points(self.pointa, self.pointb, True)
        assert self.sidebc.set_equation_from_points(self.pointb, self.pointc, self.radius1, self.is_concave1) is not False
        print(self.pointb.x, self.pointb.y, self.pointc.x, self.pointc.y, self.radius1, self.is_concave1, self.sidebc.center.x, self.sidebc.center.y)
        self.sidecd.set_equation_from_points(self.pointc, self.pointd, True)
        assert self.sideda.set_equation_from_points(self.pointd, self.pointa, self.radius2, self.is_concave2) is not False
        print(self.pointd.x, self.pointd.y, self.pointa.x, self.pointa.y, self.radius2, self.is_concave2, self.sideda.center.x, self.sideda.center.y)
        self.sides = [self.sideab, self.sidebc, self.sidecd, self.sideda]

class DiamondMedium(OpticalMedium):
    """ Milieu: Diamant """
    def __init__(self, coord: tuple[float, float], direction: float, size: tuple, can_be_rotated = False, line_direction: float|None = None) -> None:
        super().__init__(coord, direction, size, (109, 228, 255), (2.39, 1.0e-14), [], can_be_rotated, line_direction)
        self.size = size
        self.type = "DiamondMedium"

class GlassMedium(OpticalMedium):
    """ Milieu: Verre (verre le plus courant en optique: verre crown dur (K5)) """
    def __init__(self, coord: tuple[float, float], direction: float, size: tuple, can_be_rotated = False, line_direction: float|None = None) -> None:
        super().__init__(coord, direction, size, (205, 205, 205), (1.522, 4.59e-15), [], can_be_rotated, line_direction)
        self.size = size
        self.type = "GlassMedium"

class WaterMedium(OpticalMedium):
    """ Milieu: Eau """
    def __init__(self, coord: tuple[float, float], direction: float, size: tuple, can_be_rotated = False, line_direction: float|None = None) -> None:
        super().__init__(coord, direction, size, (100, 150, 200), (1.320, 5.191e-15), [], can_be_rotated, line_direction)
        self.size = size
        self.type = "WaterMedium"

# Miroir
class Mirror(Block):
    """ Miroir """
    def __init__(self, coord: tuple[float,float], direction: float, can_be_rotated = False, line_direction: float|None = None) -> None:
        super().__init__(coord, direction, "assets/textures/mirror.png", (200,40), can_be_rotated, line_direction)
        self.sideda.reflective = True
        self.type = "Mirror"

class BifacialMirror(Block):
    """ Miroir Bifacial """
    def __init__(self, coord: tuple[float,float], direction: float, can_be_rotated = False, line_direction: float|None = None) -> None:
        super().__init__(coord, direction, "assets/textures/bifacial_mirror.png", (200, 40), can_be_rotated, line_direction)
        self.sideda.reflective = True
        self.sidebc.reflective = True
        self.type = "BifacialMirror"

class MirrorCube(Block):
    """ Cube Miroir """
    def __init__(self, coord: tuple[float, float], direction: float, can_be_rotated = False, line_direction: float|None = None) -> None:
        super().__init__(coord, direction, "assets/textures/mirror_cube.png", (64,64), can_be_rotated, line_direction)
        self.sideab.reflective = True
        self.sidebc.reflective = True
        self.sidecd.reflective = True
        self.sideda.reflective = True
        self.type = "MirrorCube"

# Capteur
class Sensor(Block):
    """ Capteur """
    def __init__(self, coord: tuple[float, float], direction: float,
                 trigger_id: int, can_be_rotated = False, line_direction: float|None = None) -> None:
        self.activated = False
        super().__init__(coord, direction, "assets/textures/sensor.png", (97, 34), can_be_rotated, line_direction)
        self.sideab.ignore = True
        self.sidecd.ignore = True

        
        self.trigger_id = trigger_id

        self.type = "Sensor"

    def update_surface(self):
        """ Se dessine """
        temp_surface = self.image.copy()
        if self.activated:
            image_pixel = pygame.PixelArray(temp_surface)
            image_pixel.replace((255, 0, 0), (0, 255, 0))
            del image_pixel
        self.surface = screen.get_surface((self.a, self.b), temp_surface, self.direction)

# Blocs activables
class TriggerableBlock(Block):
    """ Bloc activable par trigger """
    def __init__(self, coord: tuple[float, float], direction: float, texture_path: str,
        size: tuple, trigger_id: int, can_be_rotated = False, line_direction: float|None = None) -> None:
        super().__init__(coord, direction, texture_path, size, can_be_rotated, line_direction)

        self.trigger_id = trigger_id
        self.type = "TriggerableBlock"

    def activate(self, activated_trigger_list: list):
        """ S'active """

# Générateur laser
class LaserGenerator(Block):
    """ Pointeur laser """
    def __init__(self, coord: tuple[float,float], direction: float, color: dict, trigger_id: int, can_be_rotated = False, line_direction: float|None = None) -> None:
        super().__init__(coord, direction, "assets/textures/laser_generator.png", (42,147), can_be_rotated, line_direction, antialiased=False)
        self.trigger_id = trigger_id

        # Couleur du laser qui sort
        self.color = color

        self.set_corners()
        self.type = "LaserGenerator"

    def set_corners(self) -> None:
        """ Trouve les coordonnées des 4 coins du rectdirection et du point de génération de laser """
        super().set_corners()
        self.generator_point = Point(
            (self.pointb.x + self.pointc.x) / 2,
            (self.pointb.y + self.pointc.y) / 2
            )

class DisappearingBlock(TriggerableBlock):
    """ Bloc qui devient traversable """
    def __init__(self, coord: tuple[float, float], direction: float, trigger_id: int, can_be_rotated = False, line_direction: float|None = None) -> None:
        super().__init__(coord, direction, "assets/textures/disappearing_block.png", (128,128), trigger_id, can_be_rotated, line_direction)

        self.type = "DisappearingBlock"
        self.image_normal_path = "assets/textures/disappearing_block.png" # Image originale
        self.image_transparent_path = "assets/textures/transparent_block.png" # Image transparente

    def activate(self, activated_trigger_list: list):
        """ S'active """
        if self.trigger_id in activated_trigger_list:
            self.sideab.ignore = True
            self.sidebc.ignore = True
            self.sidecd.ignore = True
            self.sideda.ignore = True
            self.set_image(self.image_transparent_path) # Changer pour la texture transparente
        else:
            self.sideab.ignore = False
            self.sidebc.ignore = False
            self.sidecd.ignore = False
            self.sideda.ignore = False
            self.set_image(self.image_normal_path) # Changer pour la texture normale

class MovingBlock(TriggerableBlock):
    """ Block qui bouge quand il est activé """
    def __init__(self, coord1: tuple[float, float], coord2: tuple[float, float],
                 direction: float, trigger_id: int, can_be_rotated = False, line_direction: float|None = None) -> None:
        super().__init__(coord1, direction, "assets/textures/moving_block.png", (128,128), trigger_id, can_be_rotated, line_direction)

        self.coord1 = coord1
        self.coord2 = coord2

        self.type = "MovingBlock"

    def activate(self, activated_trigger_list: list):
        """ S'active """
        if self.trigger_id in activated_trigger_list:
            self.set_position(self.coord2)
        else:
            self.set_position(self.coord1)

# Overlay
class Overlay(Block):
    """ Surbrillance """
    def __init__(self, coord: tuple[float,float], direction: float, size: tuple, can_be_rotated = False, line_direction: float|None = None) -> None:
        super().__init__(coord, direction, "assets/textures/overlay.png", size, can_be_rotated, line_direction, antialiased=False)

    def set_attributes(self, coord: tuple[float,float], direction: float, size: tuple) -> None:
        """ Changer les attributs de l'overlay """
        self.x = coord[0]
        self.y = coord[1]
        self.direction = direction
        self.a = size[0]
        self.b = size[1]
        self.set_corners()
        self.set_drawing_point()
        self.set_sides()
        self.update_surface()

# Bloc de fin de salle
class FinishBlock(Sensor):
    def __init__(self, coord: tuple[float, float], direction: float, size: tuple[int,int], can_be_rotated = False, line_direction: float|None = None) -> None:
        super().__init__(coord, direction, 999, can_be_rotated, line_direction)
        self.a, self.b = size
        self.set_corners()
        self.set_drawing_point()
        self.set_sides()
        
        self.sidebc.ignore = True
        self.sideda.ignore = True
        self.set_image("assets/textures/image.png")
        self.type = "FinishBlock"
    
    def update_surface(self):
        """ Se dessine """
        self.surface = screen.get_surface((self.a, self.b), self.image, self.direction)
        