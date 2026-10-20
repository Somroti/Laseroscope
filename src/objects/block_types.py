""" La liste de blocs du jeu """
from objects.block import Block

# Bloc Plein
class PlainBlock(Block):
    """ Bloc plein / mur simple """
    def __init__(self, coord: tuple, angle):
        super().__init__(coord, angle,"assets/textures/plain_block.png", (128, 128))

# Miroir
class Mirror(Block):
    """ Miroir """
    def __init__(self, coord: tuple, angle):
        super().__init__(coord, angle, "assets/textures/mirror.png", (200,40))
        self.sideda.reflective = True

class BifacialMirror(Block):
    """ Miroir Bifacial """
    def __init__(self, coord: tuple, angle):
        super().__init__(coord, angle, "assets/textures/bifacial_mirror.png", (200, 40))
        self.sideda.reflective = True
        self.sidebc.reflective = True

# Générateur laser
class LaserGenerator(Block):
    """ Pointeur laser """
    def __init__(self, coord: tuple, angle):
        super().__init__(coord, angle, "assets/textures/image.png", (40,40))

# Overlay
class Overlay(Block):
    """ Surbrillance """
    def __init__(self, coord: tuple, angle, size: tuple):
        super().__init__(coord, angle, "assets/textures/overlay.png", size)