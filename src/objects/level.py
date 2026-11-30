""" Niveau """
import json
from objects.block_types import *
from objects.block import Block
from objects.misc import to_absolute_path, Color

class Room:
    """ Salle """
    def __init__(self, block_list: list[Block], background_path: str) -> None:
        self.block_list = block_list
        self.background_path = background_path

class Level:
    """ Niveau composé de salles """
    def __init__(self, path: str) -> None:
        self.path = to_absolute_path(path)
        self.name = ""
        self.room_list = []

    def load(self) -> None:
        """ Charger un niveau à partir de son chemin """
        print("Level loading...")
        with open(self.path, "r") as w:
            f = json.load(w)
        self.name = f["name"]
        room_list = f["room_list"]
        new_room_list = []
        for room in room_list:

            block_list = room["block_list"]
            background_path = room["background_path"]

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
                    case "FinishBlock":
                        new_block_list.append(FinishBlock((block["x"], block["y"]), block["direction"], block["size"], block["can_be_rotated"], block["line"]))
                    case "Lens":
                        blocked_colors = []
                        for blocked_color in block["blocked_colors"]:
                            for i in Color.COLORLIST:
                                if i["name"] == blocked_color:
                                    blocked_colors.append(i)
                        new_block_list.append(Lens((block["x"], block["y"]), block["direction"],
                                                            tuple(block["size"]), tuple(block["rgb_color"]),
                                                            tuple(block["cauchys_coefficients"]), blocked_colors, block["radii"], block["can_be_rotated"], block["line"]))

            new_room_list.append(Room(new_block_list, background_path))
            self.room_list = new_room_list[:]

        print(f"Level loaded from {self.path}!")

    def save(self) -> None:
        """ Sauvegarder le niveau en JSON dans le chemin """
        new_room_list = []
        for room in self.room_list:
            new_block_list = []
            for block in room.block_list:
                new_block_list.append(block.to_dict())
            new_room_list.append({"block_list": new_block_list, "background_path": room.background_path})

        save = {"name": self.name, "room_list": new_room_list}

        with open(self.path, "w") as f:
            json.dump(save, f, indent=4)

        print(f"Level saved to {self.path}!")

    def create(self, name: str) -> None:
        """ Créer un niveau dans le chemin """
        self.name = name

