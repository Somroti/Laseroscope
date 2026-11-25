""" Niveau """
from objects.block_types import *
from objects.misc import to_absolute_path, Color
import json

class Level:
    def __init__(self, path: str) -> None:
        self.path = to_absolute_path(path)
        self.name = ""
        self.block_list = []
        self.background_color = (0, 0, 0)

    def load(self) -> None:
        """ Charger un niveau à partir de son chemin """
        print("Level loading...")
        with open(self.path, "r") as w:
            f = json.load(w)
        self.name = f["name"]
        block_list = f["block_list"]

        # Charger les blocs un par un
        new_block_list = []
        for block in block_list:
            match block["type"]:
                case "Mirror":
                    new_block_list.append(Mirror((block["x"], block["y"]), block["direction"], block["can_be_rotated"], block["line"]))
                case "BifacialMirror":
                    new_block_list.append(BifacialMirror((block["x"], block["y"]), block["direction"], block["can_be_rotated"], block["line"]))
                case "MirrorCube":
                    new_block_list.append(MirrorCube((block["x"], block["y"]), block["direction"], block["can_be_rotated"], block["line"]))
                case "Sensor":
                    new_block_list.append(Sensor((block["x"], block["y"]), block["direction"], block["trigger_id"], block["can_be_rotated"], block["line"]))
                case "LaserGenerator":
                    for i in Color.COLORLIST:
                        if i["name"] == block["color"]:
                            color = i
                    new_block_list.append(LaserGenerator((block["x"], block["y"]), block["direction"], color, block["trigger_id"], block["can_be_rotated"], block["line"]))
                case "DisappearingBlock":
                    new_block_list.append(DisappearingBlock((block["x"], block["y"]),
                                                            block["direction"], block["trigger_id"], block["can_be_rotated"], block["line"]))
                case "MovingBlock":
                    new_block_list.append(MovingBlock((block["x"], block["y"]), block["coord2"],
                                                      block["direction"], block["trigger_id"], block["can_be_rotated"], block["line"]))
                case "PlainBlock":
                    new_block_list.append(PlainBlock((block["x"], block["y"]), block["direction"], block["can_be_rotated"], block["line"]))
                case "DiamondMedium":
                    new_block_list.append(DiamondMedium((block["x"], block["y"]), block["direction"], tuple(block["size"]), block["can_be_rotated"], block["line"]))
                case "GlassMedium":
                    new_block_list.append(GlassMedium((block["x"], block["y"]), block["direction"], tuple(block["size"]), block["can_be_rotated"], block["line"]))
                case "WaterMedium":
                    new_block_list.append(WaterMedium((block["x"], block["y"]), block["direction"], tuple(block["size"]), block["can_be_rotated"], block["line"]))
                case "OpticalMedium":
                    blocked_colors = []
                    for blocked_color in block["blocked_colors"]:
                        for i in Color.COLORLIST:
                            if i["name"] == blocked_color:
                                blocked_colors.append(i)
                    new_block_list.append(OpticalMedium((block["x"], block["y"]), block["direction"],
                                                        tuple(block["size"]), tuple(block["rgb_color"]),
                                                        tuple(block["cauchys_coefficients"]), blocked_colors, block["can_be_rotated"], block["line"]))

        self.block_list = new_block_list[:]

        self.background_color = f["background_color"]

        print(f"Level loaded from {self.path}!")

    def save(self) -> None:
        """ Sauvegarder le niveau en JSON dans le chemin """
        new_block_list = []
        for block in self.block_list:
            new_block_list.append(block.to_dict())

        save = {"name": self.name, "block_list": new_block_list, "background_color": self.background_color}

        with open(self.path, "w") as f:
            json.dump(save, f, indent=4)

        print(f"Level saved to {self.path}!")

    def create(self, name: str, background_color: tuple[int, int, int]) -> None:
        """ Créer un niveau dans le chemin """
        self.name = name
        self.background_color = background_color