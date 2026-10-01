# Classe qui hérite de block
from objects.block import Block

class Miror(Block):
    def __init__(self, coord: tuple, angle):
        Block.__init__(self, coord, angle,"assets/textures/miror.png", (200,40))