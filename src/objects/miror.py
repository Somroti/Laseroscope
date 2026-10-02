""" Classe qui hérite de block """
from objects.block import Block

class Miror(Block):
    """ Miroir """
    def __init__(self, coord: tuple, angle):
        super().__init__(coord, angle,"assets/textures/miror.png", (200,40))

        self.sideda.reflective = True