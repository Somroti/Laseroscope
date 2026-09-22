import pygame
from objects.misc import relative_path

class Sound:
    def __init__(self, path):
        self.sound = pygame.mixer.Sound(relative_path(path))

    def play(self, volume = 10):
        """Se lance. Définir un volume lors du lancement (par défaut 10)"""
        self.sound.set_volume(volume)
        self.sound.play()

    def stop(self):
        """S'arrête"""
        self.sound.stop()
