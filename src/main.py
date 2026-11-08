""" Jeu NSI """

# Imports
import pygame
from importlib import util
from objects.block_types import *
from objects.button import *
from objects.sound import Sound
from objects.laser import Laser
from objects.misc import Color, screen
from objects.level import Level

# Initialisation pygame
pygame.init()

# Initialisation Discord RPC
if util.find_spec("pypresence", package=None):
    from objects.rich_presence import RPC
    drpc = RPC()
else:
    drpc = None

# Initialisation objets
music1 = Sound("assets/sounds/music.mp3")
music2 = Sound("assets/sounds/music2.mp3")
laser_list = []
main_1 = Level("assets/main_levels/main_1.json")
main_1.load()
# main_1.block_list = [
#     # Mirror((500,500), 0),
#     # Mirror((500,300), 180),
#     # Mirror((200,100), 15),
#     # BifacialMirror((150, 100), 0),
#     # MirrorCube((1500, 900), 60),
#     # PlainBlock((800, 500), 0),
#     # LaserGenerator((500, 400), 0, Color.RED, 2),
#     # LaserGenerator((200, 500), 35, Color.GREEN, 1),
#     # Sensor((900,200), 45, 1),
#     # Sensor((900,800), 45, 2),
#     # DisappearingBlock((200,900), 86, 1),
#     # MovingBlock((630,984),(845,320),0,2),
#     # Mirror((942.3333333333334, 722.9166666666666), 250),
#     # Mirror((1209.0, 681.25), 55),
#     LaserGenerator((500, 400), 0, Color.BLUE, 0),
#     DiamondMedium((500, 900),0,(500,500))
#     ]
block_list = main_1.block_list
button_list = [
    Button((0,0), "assets/textures/image.png", (20, 20)),
    ToggleButton((1000,0), "assets/textures/image.png", (20, 20)),
    TextEntryButton((0,1000), "assets/textures/image.png", (20, 20))
    ]
activated_trigger_list = [0] # Trigger 0 = TOUJOURS ACTIVÉ
overlay = Overlay((0,0), 0, (1,1))

# Initialisation des variables
control_selected_block = None
drag_selected_block = None
mode = 0 # Control : 0, Drag : 1, Build : 2
text_entry_selected = None

did_object_moved = True

left_pressed = False
right_pressed = False

# Horloge
clock = pygame.time.Clock()

# Boucle principale
running = True

# ---------- Boucle principale ----------
while running:
    # Delta time en secondes (aled c de la physique)
    dt = clock.tick(60) / 1000.0

    # ********** ÉVÉNEMENTS **********
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.VIDEORESIZE:
            screen.update_size()


        # ---------- Détections des touches ----------
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_1:
                music1.play(10)
            if event.key == pygame.K_2:
                music1.stop()
            if event.key == pygame.K_3:
                music2.play()
            if event.key == pygame.K_4:
                music2.stop()

            # Translater un bloc (control)
            if event.key == pygame.K_d and control_selected_block is not None:
                control_selected_block.set_position((control_selected_block.x + 75, control_selected_block.y))
                did_object_moved = True
            if event.key == pygame.K_q and control_selected_block is not None:
                control_selected_block.set_position((control_selected_block.x - 75, control_selected_block.y))
                did_object_moved = True
            if event.key == pygame.K_z and control_selected_block is not None:
                control_selected_block.set_position((control_selected_block.x, control_selected_block.y - 75))
                did_object_moved = True
            if event.key == pygame.K_s and control_selected_block is not None:
                control_selected_block.set_position((control_selected_block.x, control_selected_block.y + 75))
                did_object_moved = True

            # Tourner un bloc (control)
            if event.key == pygame.K_a and control_selected_block is not None:
                control_selected_block.set_angle((control_selected_block.angle + 45))
                did_object_moved = True
            if event.key == pygame.K_e and control_selected_block is not None:
                control_selected_block.set_angle((control_selected_block.angle - 45))
                did_object_moved = True
            if event.key == pygame.K_c and control_selected_block is not None:
                control_selected_block.set_angle(0)
                did_object_moved = True

            # Changer de mode
            # Control : 0, Drag : 1, Build : 2
            if event.key == pygame.K_o:
                mode += 1
                if mode == 3:
                    mode = 0
                print("Mode:", mode)
                if mode != 0:
                    control_selected_block = None


        # ---------- Entrée de texte de TextEntryButton ----------
        if text_entry_selected is not None:
            if not text_entry_selected.selected:
                text_entry_selected = None
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_BACKSPACE:
                    text_entry_selected.add_character("")
                elif event.key == pygame.K_RETURN:
                    text_entry_selected.click_changed(None) # Désélectionne
                else:
                    text_entry_selected.add_character(event.unicode)


        # ---------- Détection des clics ----------

        # Clic tenu
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == pygame.BUTTON_LEFT:
                left_pressed = True
                drag_selected_block = None
            if event.button == pygame.BUTTON_RIGHT:
                right_pressed = True
                drag_selected_block = None

        # Clic relâché
        if event.type == pygame.MOUSEBUTTONUP:
            if event.button == pygame.BUTTON_LEFT:
                left_pressed = False
            if event.button == pygame.BUTTON_RIGHT:
                right_pressed = False


    # ---------- Contrôles de blocs ----------

    # Surbrillance control_selected_block
    if control_selected_block is not None:
        overlay = Overlay((control_selected_block.x, control_selected_block.y),
                          control_selected_block.angle,
                          (control_selected_block.a, control_selected_block.b)
                          )
    else:
        overlay = Overlay((0,0), 0, (1,1))

    # Selection d'un bloc
    for block in block_list:
        if left_pressed or right_pressed:
            if block.is_point_in_block(
                    screen.get_real_mouse_pos()):
                if mode == 1 and drag_selected_block is None:
                    drag_selected_block = block
                elif mode == 0:
                    control_selected_block = block
                    break
            elif mode == 0:
                control_selected_block = None

    # Appliquer le drag
    if drag_selected_block is not None:
        if left_pressed:
            drag_selected_block.set_position(screen.get_real_mouse_pos())
            did_object_moved = True
        if right_pressed:
            drag_selected_block.set_angle(drag_selected_block.angle + 5)
            did_object_moved = True


    # ---------- Boutons ----------

    # Clic bouton
    for button in button_list:
        if left_pressed:
            if button.is_point_in_block(
                    screen.get_real_mouse_pos()):
                button.click_changed(True)
        else:
            button.click_changed(False)
        # print(type(button), button.value)

        if isinstance(button, TextEntryButton):
            if left_pressed and not button.is_point_in_block(
                    screen.get_real_mouse_pos()):
                text_entry_selected = None
                button.click_changed(None)
            elif button.selected:
                text_entry_selected = button


    # ********** MISES À JOUR **********
    if did_object_moved:
        did_object_moved = False

        # ---------- Mise à jour des lasers ----------

        laser_list = [] # Liste réinitialisée

        # Pointeur laser
        for block in block_list:
            if isinstance(block, LaserGenerator):
                if block.trigger_id in activated_trigger_list:
                    # Intensité lumineuse d'un laser de thérapie photothermique estimée autour des 20 000 W/m²
                    laser_list.append(Laser((block.generator_point.x, block.generator_point.y), block.angle, block.color, block.sidebc, 20000))

        waiting_lasers = []
        for laser in laser_list:
            previous_laser = laser

            redo = True
            while redo:
                redo = False

                added_lasers = previous_laser.test_collision(block_list) # Renvoie liste vide si pas de changement
                for added_laser in added_lasers:
                    waiting_lasers.append(added_laser)
                    print(added_laser.angle)
                print(added_lasers)

                if len(waiting_lasers) != 0:

                    # Si le nouveau laser est le doublon d'un existant,
                    # on l'oublie (pour éviter les crashs ^^)
                    do_same_laser_exist = False
                    for laser2 in laser_list:
                        if laser2 == waiting_lasers[0]:
                            do_same_laser_exist = True

                    # On change la liste ou pas
                    if not do_same_laser_exist:
                        laser_list.append(waiting_lasers[0]) # La liste change
                        redo = True
                        previous_laser = waiting_lasers.pop(0)

                    # input("Pass") # Stopper pour les tests


        # ---------- Mise à jour des capteurs et blocs activables ----------

        activated_trigger_list = [0] # Liste réinitialisée

        for block in block_list:
            # Capteur
            if isinstance(block, Sensor):
                block.activated = False

                for side in block.sides:
                    for laser in laser_list:
                        if side.get_collision_with_line(laser) is not None:
                            block.activated = True

                if block.activated:
                    if not block.trigger_id in activated_trigger_list:
                        activated_trigger_list.append(block.trigger_id)            

            # Bloc activable
            if isinstance(block, TriggerableBlock):
                block.activate(activated_trigger_list)

    # ---------- Rendu ----------

    # Fond
    screen.draw()

    # Lasers et blocs
    for block in block_list:
        block.draw()
    for laser in laser_list:
        laser.draw()

    # Overlay par-dessus
    overlay.draw()

    # Boutons puis fond
    for button in button_list:
        button.draw()
    screen.draw_borders()

    # Fenêtre actualisée
    pygame.display.flip()

# Nettoyage
main_1.save()
pygame.quit()
if drpc is not None:
    drpc.close()
