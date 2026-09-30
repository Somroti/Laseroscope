# Block Plain qui hérite de block
from objects.block import Block

class PlainBlock(Block):
    def __init__(self, coord: tuple, angle):
        Block.__init__(self, coord, angle,"assets/textures/plain_block.png", (128, 128))