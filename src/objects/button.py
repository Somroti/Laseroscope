""" Types de boutons """
from objects.block import Block
from objects.misc import to_absolute_path
from pygame.image import load

class Button(Block):
    """ N'importe quel élément d'interface utilisateur
     Texture modifiable avec set_image et id optionnel si le bouton a un comportement """
    def __init__(self, coord: tuple[float,float], texture_path: str, size: tuple, id=0) -> None:
        super().__init__(coord, 0, texture_path, size)
        self.sideab.ignore = True
        self.sidebc.ignore = True
        self.sidecd.ignore = True
        self.sideda.ignore = True
        self.id = id

        self.value = False
        self.hidden = False

    def click_changed(self, left_pressed: bool | None) -> None:
        """ Clic changé """
        self.value = left_pressed

    def set_image(self, new_image: str) -> None:
        self.texture_path = new_image
        self.image = load(to_absolute_path(self.texture_path)).convert_alpha()

class ToggleButton(Button):
    """ Bouton poussoir """
    def __init__(self, coord: tuple[float,float], texture_path: str, size: tuple, id=0) -> None:
        super().__init__(coord, texture_path, size, id)

        self.was_clicked = False

    def click_changed(self, left_pressed: bool | None) -> None:
        """ Clic changé """
        if self.was_clicked and not left_pressed:
            self.value = not self.value

        self.was_clicked = left_pressed

class TextEntryButton(Button):
    """ Entrée texte """
    def __init__(self, coord: tuple[float,float], texture_path: str, size: tuple, id=0) -> None:
        super().__init__(coord, texture_path, size, id)

        self.was_clicked = False
        self.selected = False
        self.value = ""

    def click_changed(self, left_pressed: bool | None) -> None:
        """ Clic changé """
        if left_pressed is None:
            self.selected = False

        elif self.was_clicked and not left_pressed:
            self.selected = True

        self.was_clicked = left_pressed

    def add_character(self, char: str) -> None:
        """ Entrée du texte """
        if char == "":
            if len(self.value) >= 1:
                self.value = self.value[:-1]

        else:
            self.value += char
