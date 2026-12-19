""" Types de boutons """
from objects.block import Block
from objects.misc import screen, to_absolute_path
from objects.geometry import Line, Point
import pygame

class UI(Block):
    """ N'importe quel élément d'interface utilisateur
     Texture modifiable avec set_image et id optionnel si le bouton a un comportement """
    def __init__(self, coord: tuple[float,float], texture_path: str, size: tuple, id=0, hidden=False, layer:int=0) -> None:
        super().__init__(coord, 0, texture_path, size)
        self.sideab.ignore = True
        self.sidebc.ignore = True
        self.sidecd.ignore = True
        self.sideda.ignore = True
        self.id = id
        self.priority = layer

        self.hidden = hidden

class Button(Block):
    """ N'importe quel bouton
     Texture modifiable avec set_image et id optionnel si le bouton a un comportement """
    def __init__(self, coord: tuple[float,float], texture_path: str, size: tuple, id=0, hidden=False, name:str|None=None, layer:int=0) -> None:
        self.mouse_on = False
        super().__init__(coord, 0, texture_path, size)
        self.sideab.ignore = True
        self.sidebc.ignore = True
        self.sidecd.ignore = True
        self.sideda.ignore = True
        self.id = id
        self.name = name
        self.priority = layer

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
    def __init__(self, coord: tuple[float,float], texture_path: str, size: tuple, id=0, hidden=False, layer:int=0) -> None:
        super().__init__(coord, texture_path, size, id, hidden)
        self.priority = layer

        self.was_clicked = False

    def click_changed(self, left_pressed: bool | None) -> None:
        """ Clic changé """
        if self.was_clicked and not left_pressed:
            self.value = not self.value

        self.was_clicked = left_pressed

class DraggableButton(Button):
    def __init__(self, coord: tuple[float,float], texture_path: str, size: tuple, line: tuple[float,float], id=0, hidden=False, layer:int=0) -> None:
        super().__init__(coord, texture_path, size, id, hidden)
        self.priority = layer
        self.line = Line(None, None, True) # Line initialisée aléatoirement, pour ensuite appeler la méthode set_equation_from_points()
        self.line.set_equation_from_points(Point(self.x, line[0]), Point(self.x, line[1]), True)
        self.value = (self.y - self.line.start.y) / self.line.end.y
    
    def click_changed(self, left_pressed: bool | None):
        """ Clic changé """
        if left_pressed:
            new_y = screen.get_real_mouse_pos()[1]
            if self.line.start.y < new_y < self.line.end.y:
                self.set_position((self.x, new_y))
                self.value = (new_y - self.line.start.y) / self.line.end.y
                # print(self.value)

class TextEntryButton(Button):
    """ Entrée de texte """
    def __init__(self, coord: tuple[float,float], texture_path: str, size: tuple, id=0, hidden=False, layer:int=0) -> None:
        super().__init__(coord, texture_path, size, id, hidden)
        self.priority = layer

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
    def __init__(self, coord: tuple[float, float], text: str, size: int, color: pygame.typing.ColorLike, outline_color: pygame.typing.ColorLike="black",
                 id=0, hidden=False, font_path="assets/fonts/JetBrainsMono-Regular.ttf", outline: int=0, max_length:int|None=None, layer:int=0) -> None:
        self.text = text
        self.coord = coord
        self.color = color
        self.outline_color = outline_color
        self.font_path = to_absolute_path(font_path)
        self.id = id
        self.hidden = hidden
        self.max_length = max_length
        self.priority = layer

        self.size = size
        self.actual_size = size
        if self.max_length is not None:
            if len(self.text) > self.max_length:
                self.actual_size = int(self.size/len(self.text)*self.max_length)

        self.font = pygame.font.Font(self.font_path, self.actual_size) # Créer un objet de texte
        self.outline_font = pygame.font.Font(self.font_path, self.actual_size)
        self.outline = outline
        if self.outline != 0:
            self.outline_font.outline = outline
            self.outline_surface = self.outline_font.render(self.text, True, self.outline_color)
            self.final_outline_surface = screen.get_surface(self.outline_surface.get_size(),
                                                self.outline_surface, antialiasing=False)
        self.text_surface = self.font.render(self.text, True, self.color) # Créer la surface affichable
        self.final_surface = screen.get_surface(self.text_surface.get_size(),
                                                self.text_surface, antialiasing=False) 
        

    def update_text(self, new_text:str|None=None, new_color:pygame.typing.ColorLike|None=None, new_outline_color:pygame.typing.ColorLike|None=None,
                    new_font:pygame.typing.FileLike|None=None, new_size:int|None=None, outline: int|None=None) -> None:
        """ Mettre à jour le texte avec du nouveau texte et/ou une nouvelle couleur """
        if new_text is not None:
            self.text = new_text

        if new_size is not None:
            self.size = new_size
        self.actual_size = self.size
        
        if self.max_length is not None:
            if len(self.text) > self.max_length:
                self.actual_size = int(self.size/len(self.text)*self.max_length)
        
        if new_color is not None:
            self.color = new_color
        if new_outline_color is not None:
            self.outline_color = new_outline_color
        if new_font is not None:
            self.font_path = to_absolute_path(new_font)
        self.font = pygame.font.Font(self.font_path, self.actual_size)

        self.outline_font = pygame.font.Font(self.font_path, self.actual_size)
        if outline is not None:
            self.outline = outline
        self.outline_font.outline = self.outline

        self.text_surface = self.font.render(self.text, True, self.color) # Mettre à jour la surface
        
        self.final_surface = screen.get_surface(self.text_surface.get_size(),
                                                self.text_surface, antialiasing=False)
                                                # mettre la surface à la bonne taille
        if self.outline != 0:
            self.outline_surface = self.outline_font.render(self.text, True, self.outline_color) # Mettre à jour la surface
            self.final_outline_surface = screen.get_surface(self.outline_surface.get_size(),
                                                    self.outline_surface, antialiasing=False)
    
    def update_surface(self):
        """ Met à jour la surface en mémoire """
        self.final_surface = screen.get_surface(self.text_surface.get_size(),
                                                    self.text_surface, antialiasing=False)
                                                        # mettre la surface à la bonne taille
        if self.outline != 0:
            self.final_outline_surface = screen.get_surface(self.outline_surface.get_size(),
                                                            self.outline_surface, antialiasing=False)

    def draw(self) -> None:
        """ Dessiner le texte"""
        screen.universal_drawing(self.coord, self.final_surface)
        if self.outline != 0:
            screen.universal_drawing(self.coord, self.final_outline_surface)