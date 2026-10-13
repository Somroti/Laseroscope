""" Jeu NSI """
from copy import copy
import pygame
from objects.block_types import *
from objects.sound import Sound
from objects.laser import Laser
from objects.misc import screen

# Initialisation
pygame.init()

music1 = Sound("assets/sounds/music.mp3")
music2 = Sound("assets/sounds/music2.mp3")
laser_list = [Laser((350,70), 16)]
block_list = [
    Mirror((500,500), 45), # Miroir
    Mirror((100, 350), 250),
    Mirror((200,100), 225),
    PlainBlock((800, 500), 0)
    # Block((900,400), 248, "assets/textures/image.png", (200,40)),
    ]
selected_block = None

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

        if event.type == pygame.VIDEORESIZE:
            screen.update_size()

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

            # Bouger un bloc (insatble)
            if event.key == pygame.K_d and selected_block is not None:
                selected_block.change_position((selected_block.x + 75, selected_block.y))
            if event.key == pygame.K_q and selected_block is not None:
                selected_block.change_position((selected_block.x - 75, selected_block.y))
            if event.key == pygame.K_z and selected_block is not None:
                selected_block.change_position((selected_block.x, selected_block.y - 75))
                # Le + monte vers le bas :(
            if event.key == pygame.K_s and selected_block is not None:
                selected_block.change_position((selected_block.x, selected_block.y + 75))

            if event.key == pygame.K_a and selected_block is not None:
                selected_block.change_angle((selected_block.angle - 90))
            if event.key == pygame.K_e and selected_block is not None:
                selected_block.change_angle((selected_block.angle + 90))
            if event.key == pygame.K_c and selected_block is not None:
                selected_block.change_angle(0)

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

    for block in block_list:
        if left_pressed:
            if block.is_point_in_block(
                    screen.get_real_mouse_pos()):  # Check d'abord si left pressed: evite les maths inutiles
                selected_block = block

    # Appliquer le drag
    if selected_block is not None:
        if left_pressed:
            selected_block.change_position(screen.get_real_mouse_pos())
        if right_pressed:
            selected_block.change_angle(selected_block.angle + 5)

    # Application des collisions
    for laser in copy(laser_list):
        new_laser_list = laser.test_collision(block_list, laser_list) # Renvoie None si pas de changement
        if new_laser_list is not None:
            laser_list = new_laser_list # La liste change

    # Rendu
    screen.draw()
    for block in block_list:
        block.draw()
    for laser in laser_list:
        laser.draw()
    pygame.display.flip()

# Nettoyage
pygame.quit()