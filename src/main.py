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
laser_list = []
block_list = [
    Mirror((500,500), 90), # Miroir
    Mirror((100, 350), 250),
    Mirror((200,100), 15),
    PlainBlock((800, 500), 0),
    LaserGenerator((100, 500), 20),
    LaserGenerator((200, 500), 35)
    # Block((900,400), 248, "assets/textures/image.png", (200,40)),
    ]
selected_block = None
do_object_moved = True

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
                do_object_moved = True
            if event.key == pygame.K_q and selected_block is not None:
                selected_block.change_position((selected_block.x - 75, selected_block.y))
                do_object_moved = True
            if event.key == pygame.K_z and selected_block is not None:
                selected_block.change_position((selected_block.x, selected_block.y - 75))
                do_object_moved = True
                # Le + monte vers le bas :(
            if event.key == pygame.K_s and selected_block is not None:
                selected_block.change_position((selected_block.x, selected_block.y + 75))
                do_object_moved = True

            if event.key == pygame.K_a and selected_block is not None:
                selected_block.change_angle((selected_block.angle - 45))
                do_object_moved = True
            if event.key == pygame.K_e and selected_block is not None:
                selected_block.change_angle((selected_block.angle + 45))
                do_object_moved = True
            if event.key == pygame.K_c and selected_block is not None:
                selected_block.change_angle(0)
                do_object_moved = True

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
            do_object_moved = True
        if right_pressed:
            selected_block.change_angle(selected_block.angle + 5)
            do_object_moved = True

    # Si un bloc bouge
    if do_object_moved:
        laser_list = []

        # Générateur laser
        for block in block_list:
            if isinstance(block, LaserGenerator):
                laser_list.append(Laser((block.pointb.x, block.pointb.y), block.angle))
    
        # Application des collisions
        redo_laser_collision = True

        # Tant que des lasers sont créés, on recommence à vérifier les collisions
        while redo_laser_collision:
            redo_laser_collision = False

            for laser in copy(laser_list):
                # Les lasers qui ont déjà reflété / réfracté sont oubliés
                if not laser.has_summonned:
                    new_laser_list = laser.test_collision(block_list, laser_list) # Renvoie None si pas de changement
                    if new_laser_list is not None:

                        # Si le nouveau laser est le doublon d'un existant,
                        # on l'oublie (pour éviter les crashs)
                        do_same_laser_exist = False
                        # for laser2 in copy(laser_list):                 Ceci, quand il est activé, crée des bugs de collision de laser
                        #     if laser2 == new_laser_list[-1]:
                        #         do_same_laser_exist = True

                        # On change la liste ou pas
                        if not do_same_laser_exist:
                            laser_list = new_laser_list # La liste change
                            redo_laser_collision = True
                            laser.set_summon_variable(True)


        do_object_moved = False

    # Rendu
    screen.draw()
    for block in block_list:
        block.draw()
    for laser in laser_list:
        laser.draw()
        laser.set_summon_variable(False)
    pygame.display.flip()

# Nettoyage
pygame.quit()