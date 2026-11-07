""" Texte """
import pygame
from objects.misc import screen

class Text:
    """ Texte visible en jeu avec une taille et une methode de dessin"""
    def __init__(self, coord: tuple(float, float), text:str, size: int, color:tuple) -> None:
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
        width, height = self.text_surface.get_size()
        v_w = width / (screen.height / 1000) # adapter avec une taille compréhensible par le jeu
        v_h = height / (screen.height / 1000)

        screen.universal_drawing(self.coord, (v_w, v_h), self.text_surface)