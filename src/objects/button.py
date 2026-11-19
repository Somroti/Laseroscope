""" Types de boutons """
from objects.block import Block
from objects.misc import screen, to_absolute_path
import pygame

class UI(Block):
    """ N'importe quel élément d'interface utilisateur
     Texture modifiable avec set_image et id optionnel si le bouton a un comportement """
    def __init__(self, coord: tuple[float,float], texture_path: str, size: tuple, id=0, hidden=False) -> None:
        super().__init__(coord, 0, texture_path, size)
        self.sideab.ignore = True
        self.sidebc.ignore = True
        self.sidecd.ignore = True
        self.sideda.ignore = True
        self.id = id

        self.hidden = hidden

class Button(Block):
    """ N'importe quel bouton
     Texture modifiable avec set_image et id optionnel si le bouton a un comportement """
    def __init__(self, coord: tuple[float,float], texture_path: str, size: tuple, id=0, hidden=False) -> None:
        self.mouse_on = False
        super().__init__(coord, 0, texture_path, size)
        self.sideab.ignore = True
        self.sidebc.ignore = True
        self.sidecd.ignore = True
        self.sideda.ignore = True
        self.id = id

        self.value = False
        self.hidden = hidden

    def click_changed(self, left_pressed: bool | None) -> None:
        """ Clic changé """
        self.value = left_pressed

    def update_surface(self) -> None:
        """ Met à jour la surface en mémoire """
        if self.mouse_on:
            size = self.a*1.01, self.b*1.01
        else:
            size = self.a, self.b
        self.surface = screen.get_surface(size, self.image, self.direction)

class ToggleButton(Button):
    """ Bouton poussoir """
    def __init__(self, coord: tuple[float,float], texture_path: str, size: tuple, id=0, hidden=False) -> None:
        super().__init__(coord, texture_path, size, id, hidden)

        self.was_clicked = False

    def click_changed(self, left_pressed: bool | None) -> None:
        """ Clic changé """
        if self.was_clicked and not left_pressed:
            self.value = not self.value

        self.was_clicked = left_pressed

class TextEntryButton(Button):
    """ Entrée de texte """
    def __init__(self, coord: tuple[float,float], texture_path: str, size: tuple, id=0, hidden=False) -> None:
        super().__init__(coord, texture_path, size, id, hidden)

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

class Text:
    """ Texte visible en jeu avec une taille et une methode de dessin"""
    def __init__(self, coord: tuple[float, float], text: str, size: int, color: pygame.Color | tuple[int,int,int],
                 id=0, hidden=False, font_path="assets/fonts/JetBrainsMono-Regular.ttf") -> None:
        self.text = text
        self.coord = coord
        self.size = size
        self.color = color
        self.font_path = to_absolute_path(font_path)
        self.id = id
        self.hidden = hidden

        self.font = pygame.font.Font(self.font_path, self.size) # Créer un objet de texte
        self.text_surface = self.font.render(self.text, True, self.color) # Créer la surface affichable
        self.final_surface = screen.get_surface((self.text_surface.get_width()*2, self.text_surface.get_height()*2),
                                                self.text_surface, antialiasing=False)

    def update_text(self, new_text:str=None, new_color:pygame.Color | tuple[int,int,int]=None, new_font=None,
                    new_size:int=None) -> None:
        """ Mettre à jour le texte avec du nouveau texte et/ou une nouvelle couleur """
        if new_text is not None:
            self.text = new_text
        if new_color is not None:
            self.color = new_color
        if new_font is not None:
            self.font_path = to_absolute_path(new_font)
            self.font = pygame.font.Font(self.font_path, self.size)
        if new_size is not None:
            self.size = new_size
            self.font = pygame.font.Font(self.font_path, self.size)
        self.text_surface = self.font.render(self.text, True, self.color) # Mettre à jour la surface
        self.final_surface = screen.get_surface((self.text_surface.get_width(), self.text_surface.get_height()),
                                                self.text_surface, antialiasing=False)
                                                # mettre la surface à la bonne taille
    
    def update_surface(self):
        """ Met à jour la surface en mémoire """
        self.final_surface = screen.get_surface((self.text_surface.get_width(), self.text_surface.get_height()),
                                                        self.text_surface, antialiasing=False)
                                                        # mettre la surface à la bonne taille

    def draw(self) -> None:
        """ Dessiner le texte"""
        screen.universal_drawing(self.coord, self.final_surface)