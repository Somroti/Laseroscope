""" Jeu NSI """
from copy import copy
import pygame
from objects.block import Block
from objects.sound import Sound
from objects.laser import Laser
from objects.miror import Miror
from objects.plain_block import PlainBlock

# Initialisation
pygame.init()

music1 = Sound("assets/sounds/music.mp3")
music2 = Sound("assets/sounds/music2.mp3")
laser_list = [Laser((350,70), 16)]
block_list = [
    Miror((500,500), 45), # Miroir
    Miror((100, 350), 250),
    Miror((200,100), 225),
    PlainBlock((800, 500), 0),
    Block((900,400), 248, "assets/textures/image.png", (200,40)),
    ]

left_pressed = False
right_pressed = False

# Horloge
clock = pygame.time.Clock()

# Boucle principale
running = True

# Boucle principale
while running:
    # Delta time en secondes (aled c de la physique)
    dt = clock.tick(60) / 1000.0

    # Événements
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # Détections des touches
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_1:
                music1.play(10)
            if event.key == pygame.K_2:
                music1.stop()
            if event.key == pygame.K_3:
                music2.play()
            if event.key == pygame.K_4:
                music2.stop()

        # Détection des clics
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == pygame.BUTTON_LEFT:
                left_pressed = True
            if event.button == pygame.BUTTON_RIGHT:
                right_pressed = True

        if event.type == pygame.MOUSEBUTTONUP:
            if event.button == pygame.BUTTON_LEFT:
                left_pressed = False
            if event.button == pygame.BUTTON_RIGHT:
                right_pressed = False

    # Application des collisions
    for laser in copy(laser_list):
        new_laser_list = laser.test_collision(block_list, laser_list) # Renvoie None si pas de changement
        if new_laser_list is not None:
            laser_list = new_laser_list # La liste change

    # Rendu
    for block in block_list:
        block.draw()
    for laser in laser_list:
        laser.draw()
    pygame.display.flip()

# Nettoyage
pygame.quit()