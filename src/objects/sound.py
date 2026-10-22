""" Les musiques et sfx"""
import pygame
from objects.misc import relative_path

class Sound:
    """ Son qui se joue sur commande:
    - son renseigné avec son chemin relatif
    """
    def __init__(self, path) -> None:
        self.sound = pygame.mixer.Sound(relative_path(path))

    def play(self, volume = 10) -> None:
        """Se lance. Définir un volume lors du lancement (par défaut 10)"""
        self.sound.set_volume(volume)
        self.sound.play()

    def stop(self) -> None:
        """S'arrête"""
        self.sound.stop()
