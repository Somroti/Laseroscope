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
        with open(self.path, "r") as w:
            f = json.load(w)
        self.name = f["name"]
        block_list = f["block_list"]

        new_block_list = []
        for block in block_list:
            match block["type"]:
                case "Mirror":
                    new_block_list.append(Mirror((block["x"], block["y"]), block["angle"]))
                case "BifacialMirror":
                    new_block_list.append(BifacialMirror((block["x"], block["y"]), block["angle"]))
                case "MirrorCube":
                    new_block_list.append(MirrorCube((block["x"], block["y"]), block["angle"]))
                case "Sensor":
                    new_block_list.append(Sensor((block["x"], block["y"]), block["angle"], block["trigger_id"]))
                case "LaserGenerator":
                    for i in Color.COLORLIST:
                        if i["name"] == block["color"]:
                            color = i
                    print(color)
                    new_block_list.append(LaserGenerator((block["x"], block["y"]), block["angle"], color, block["trigger_id"]))
                case "DisappearingBlock":
                    new_block_list.append(DisappearingBlock((block["x"], block["y"]), block["angle"], block["trigger_id"]))
                # case "MovingBlock":
                #     new_block_list.append(MovingBlock((block["x"], block["y"]), block["angle"], block["trigger_id"]))
                case "DiamondMedium":
                    new_block_list.append(DiamondMedium((block["x"], block["y"]), block["angle"], tuple(block["size"])))
        self.block_list = new_block_list

        self.background_color = f["background_color"]

    def save(self) -> None:
        new_block_list = []
        for block in self.block_list:
            new_block_list.append(block.to_dict())

        save = {"name": self.name, "block_list": new_block_list, "background_color": self.background_color}


        with open(self.path, "w") as f:
            json.dump(save, f, indent=4)

    def create(self, name: str, background_color: tuple) -> None:
        self.name = name
        self.background_color = background_color

        # save = {"name": name, "block_list": [], "background_color": (0, 0, 0)}
        # with open(self.path, "w") as f:
        #     json.dump(save, f, indent=4)