import pygame
from objects.functions import relative_path

class Sound:
    def __init__(self, path):
        self.sound = pygame.mixer.Sound(relative_path(path))

    def play(self, volume = 10):
        self.sound.set_volume(volume)
        self.sound.play()

    def stop(self):
        self.sound.stop()