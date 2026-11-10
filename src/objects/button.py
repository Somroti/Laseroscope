""" Types de boutons """
from objects.block import Block
from objects.misc import screen
import pygame

class UI(Block):
    """ N'importe quel élément d'interface utilisateur
     Texture modifiable avec set_image et id optionnel si le bouton a un comportement """
    def __init__(self, coord: tuple[float,float], texture_path: str, size: tuple, id=0) -> None:
        super().__init__(coord, 0, texture_path, size)
        self.sideab.ignore = True
        self.sidebc.ignore = True
        self.sidecd.ignore = True
        self.sideda.ignore = True
        self.id = id

        self.hidden = False

class Button(Block):
    """ N'importe quel bouton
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
    """ Entrée de texte """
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

class Text(Button):
    """ Texte visible en jeu avec une taille et une methode de dessin"""
    def __init__(self, coord: tuple[float, float], text: str, size: int, color: tuple) -> None:
        self.text = text
        self.coord = coord
        self.size = size
        self.color = color

        self.font = pygame.font.Font(None, self.size) # Créer un objet de texte
        self.text_surface = self.font.render(self.text, True, self.color) # Créer la surface affichable

    def update_text(self, new_text=None, new_color=None) -> None:
        """ Mettre à jour le texte avec du nouveau texte et/ou une nouvelle couleur """
        if new_text is not None:
            self.text = new_text
        if new_color is not None:
            self.color = new_color
        self.text_surface = self.font.render(self.text, True, self.color) # Mettre à jour la surface

    def draw(self) -> None:
        """ Dessiner le texte"""
        width, height = self.text_surface.get_size() # obtenir la longueur et la largeur du texte

        screen.universal_drawing(self.coord, (width, height), self.text_surface)