""" La liste de blocs du jeu """
from objects.block import Block
from objects.line import Point

# Bloc Plein
class PlainBlock(Block):
    """ Bloc plein / mur simple """
    def __init__(self, coord: tuple[int|float,int|float], angle: int|float):
        super().__init__(coord, angle,"assets/textures/plain_block.png", (128, 128))

# Miroir
class Mirror(Block):
    """ Miroir """
    def __init__(self, coord: tuple[int|float,int|float], angle: int|float) -> None:
        super().__init__(coord, angle, "assets/textures/mirror.png", (200,40))
        self.sideda.reflective = True

class BifacialMirror(Block):
    """ Miroir Bifacial """
    def __init__(self, coord: tuple[int|float,int|float], angle: int|float) -> None:
        super().__init__(coord, angle, "assets/textures/bifacial_mirror.png", (200, 40))
        self.sideda.reflective = True
        self.sidebc.reflective = True

# Générateur laser
class LaserGenerator(Block):
    """ Pointeur laser """
    def __init__(self, coord: tuple[int|float,int|float], angle: int|float, color: tuple[int,int,int]) -> None:
        super().__init__(coord, angle, "assets/textures/laser_generator.png", (42,147))

        # Couleur du laser qui sort
        self.color = color

        self.set_corners()

    def set_corners(self) -> None:
        """ Trouve les coordonnées des 4 coins du rectangle et du point de génération de laser """
        super().set_corners()
        self.generator_point = Point((self.pointb.x + self.pointc.x) / 2, (self.pointb.y + self.pointc.y) / 2)

# Overlay
class Overlay(Block):
    """ Surbrillance """
    def __init__(self, coord: tuple[int|float,int|float], angle: int|float, size: tuple) -> None:
        super().__init__(coord, angle, "assets/textures/overlay.png", size)