from objects.block import Block

# Bloc Plein
class PlainBlock(Block):
    def __init__(self, coord: tuple, angle: int):
        super().__init__(coord, angle,"assets/textures/plain_block.png", (128, 128))

# Miroir
class Mirror(Block):
    def __init__(self, coord: tuple, angle: int):
        super().__init__(coord, angle,"assets/textures/mirror.png", (200,40))
        self.sideda.reflective = True