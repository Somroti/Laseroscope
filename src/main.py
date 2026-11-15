""" Jeu NSI """

# Imports
import pygame
from importlib import util
from objects.block_types import *
from objects.button import *
from objects.sound import Sound
from objects.laser import Laser
from objects.misc import Color, screen, to_absolute_path
from objects.level import Level
import json

# Initialisation pygame
pygame.init()

# Initialisation objets
music1 = Sound("assets/sounds/music.mp3")
music2 = Sound("assets/sounds/music2.mp3")
laser_list = []
main_1 = Level("assets/main_levels/main_1.json")
main_menu = Level("assets/main_levels/main_menu.json")
# Charger le menu principal
current_level = main_menu # À modifier dynamiquement
current_level.load()
block_list = current_level.block_list

# UI menu principal
ui_main_menu_list = []
button_main_menu_list = [
    Button((809, 350), "assets/textures/play.png", (600, 100), id=1),
    Button((809, 500), "assets/textures/editor.png", (600, 100), id=2),
    Button((649, 650), "assets/textures/options.png", (275, 100), id=3),
    Button((969, 650), "assets/textures/credits.png", (275, 100), id=4),
    Button((809, 800), "assets/textures/quit.png", (600, 100), id=5)
]

# UI éditeur
ui_editor_list = [
    # Fond d'éditeur : n'a pas de comportement
    UI((810, 900), "assets/textures/editor_background.png", (1620, 220)),
    UI((809, 400), "assets/textures/image.png", (1418, 700), id=2, hidden=True)
    ]
button_editor_list = [
    # Boutons pour créer des objets
    Button((120, 900), "assets/textures/mirror_item.png", (140, 140), id=1),
    Button((280, 900), "assets/textures/plain_block_item.png", (140, 140), id=3),
    Button((440, 900), "assets/textures/bifacial_mirror_item.png", (140, 140), id=4),
    Button((600, 900), "assets/textures/laser_generator_item.png", (140, 140), id=5),
    Button((760, 900), "assets/textures/mirror_cube_item.png", (140, 140), id=6),
    # Bouton pour switch de mode
    Button((1500, 900), "assets/textures/control_mode.png", (140, 140), id=2),
    # Bouton d'édition
    Button((1520, 80), "assets/textures/edit.png", (90, 90), id=7),
    Button((1520, 80), "assets/textures/back.png", (90, 90), id=100, hidden=True),
    TextEntryButton((455, 130), "assets/textures/mirror.png", (90, 45), id=101, hidden=True), # x
    Button((550, 130), "assets/textures/checkmark.png", (45, 45), id=102, hidden=True),
    TextEntryButton((455, 180), "assets/textures/mirror.png", (90, 45), id=103, hidden=True), # y
    Button((550, 180), "assets/textures/checkmark.png", (45, 45), id=104, hidden=True),
    TextEntryButton((455, 230), "assets/textures/mirror.png", (90, 45), id=105, hidden=True), # color
    Button((550, 230), "assets/textures/checkmark.png", (45, 45), id=106, hidden=True),
    TextEntryButton((455, 180), "assets/textures/mirror.png", (90, 45), id=103, hidden=True), # trigger_id
    Button((550, 180), "assets/textures/checkmark.png", (45, 45), id=104, hidden=True),
    TextEntryButton((455, 180), "assets/textures/mirror.png", (90, 45), id=103, hidden=True), # size: a
    Button((550, 180), "assets/textures/checkmark.png", (45, 45), id=104, hidden=True),
    TextEntryButton((455, 180), "assets/textures/mirror.png", (90, 45), id=103, hidden=True), # size: b
    Button((550, 180), "assets/textures/checkmark.png", (45, 45), id=104, hidden=True),
    TextEntryButton((455, 180), "assets/textures/mirror.png", (90, 45), id=103, hidden=True), # rgb
    Button((550, 180), "assets/textures/checkmark.png", (45, 45), id=104, hidden=True),
    TextEntryButton((455, 180), "assets/textures/mirror.png", (90, 45), id=103, hidden=True), # cauchi's coefficients
    Button((550, 180), "assets/textures/checkmark.png", (45, 45), id=104, hidden=True),
    TextEntryButton((455, 180), "assets/textures/mirror.png", (90, 45), id=103, hidden=True), # x2
    Button((550, 180), "assets/textures/checkmark.png", (45, 45), id=104, hidden=True),
    TextEntryButton((455, 180), "assets/textures/mirror.png", (90, 45), id=103, hidden=True), # y2
    Button((550, 180), "assets/textures/checkmark.png", (45, 45), id=104, hidden=True),
    # Bouton save
    Button((1520, 180), "assets/textures/save.png", (90, 90), id=8)
    ]
# Textes constants
fps_text = Text((10, 10), "FPS : 0", 34, Color.dict["black"])
text_list = [
    fps_text,
    Text((110, 105), "Position x:", 34, Color.dict["black"], id=101, hidden=True), # x
    Text((420, 105), "", 34, Color.dict["black"], id=102, hidden=True),
    Text((110, 155), "Position y:", 34, Color.dict["black"], id=103, hidden=True), # y
    Text((420, 155), "", 34, Color.dict["black"], id=104, hidden=True),
    Text((110, 205), "Defined color:", 34, Color.dict["black"], id=105, hidden=True), # color
    Text((420, 205), "", 34, Color.dict["black"], id=106, hidden=True)
]
activated_trigger_list = [0] # Trigger 0 = TOUJOURS ACTIVÉ
overlay = Overlay((0,0), 0, (1,1))

# Initialisation UI
ui_list = ui_main_menu_list
button_list = button_main_menu_list

# Initialisation des variables
control_selected_block = None
drag_selected_block = None
mode = 0 # Control : 0, Drag : 1, Build : 2
text_entry_selected = None
placing_block = None
did_object_moved = True
is_mouse_on_button = False
current_screen = "main_menu"

left_pressed = False
right_pressed = False

fullscreen = False
grid_visible = False

# Horloge
clock = pygame.time.Clock()

# Boucle principale
running = True

# Initialisation Discord RPC
if util.find_spec("pypresence", package=None) and False:
    from objects.rich_presence import RPC
    drpc = RPC()
else:
    drpc = None

try: # Ouvrir les paramètres
    with open(to_absolute_path("user/settings.json"), "r") as f:
        settings = json.load(f)
        start_on_fullscreen = settings["fullscreen"]
except FileNotFoundError: # Créer un fichier de paramètres par défaut
    with open(to_absolute_path("user/settings.json"), "w") as f:
        json.dump({"fullscreen": False}, f, indent=4)

# Appliquer les paramètres
if start_on_fullscreen:
    fullscreen = True
    window_before_fullscreen = (screen.width, screen.height)
    desktop_size = pygame.display.get_desktop_sizes()[0]
    screen.width, screen.height = desktop_size[0], desktop_size[1]
    screen.window = pygame.display.set_mode((screen.width, screen.height), pygame.RESIZABLE
                                            | pygame.DOUBLEBUF)
    pygame.display.toggle_fullscreen()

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
        if not text_entry_selected:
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

                # Fullscreen
                if event.key == pygame.K_F11:
                    if fullscreen:
                        fullscreen = False
                        pygame.display.toggle_fullscreen()
                        screen.width, screen.height = window_before_fullscreen
                        screen.window = pygame.display.set_mode((screen.width, screen.height), pygame.RESIZABLE
                                                                | pygame.DOUBLEBUF)
                    else:
                        fullscreen = True
                        window_before_fullscreen = (screen.width, screen.height)
                        desktop_size = pygame.display.get_desktop_sizes()[0]
                        screen.width, screen.height = desktop_size[0], desktop_size[1]
                        screen.window = pygame.display.set_mode((screen.width, screen.height), pygame.RESIZABLE
                                                                | pygame.DOUBLEBUF)
                        pygame.display.toggle_fullscreen()

                # Afficher la grille
                if current_screen == "editor":
                    if event.key == pygame.K_LALT:
                        grid_visible = not grid_visible

                # Changer de mode
                # Control : 0, Drag : 1, Build : 2
                if event.key == pygame.K_LSHIFT:
                    mode += 1
                    if mode == 3:
                        mode = 0
                    if mode != 0:
                        control_selected_block = None
                    # Changer la texture
                    for button in button_list:
                        if button.id == 2:
                            match mode:
                                case 0:
                                    button.set_image("assets/textures/control_mode.png")
                                case 1:
                                    button.set_image("assets/textures/drag_mode.png")
                                case 2:
                                    button.set_image("assets/textures/build_mode.png")

                # Supprimer un bloc
                if event.key == pygame.K_DELETE and control_selected_block is not None:
                    block_list.remove(control_selected_block)
                    control_selected_block = None
                    did_object_moved = True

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


    # ********** INTERACTIONS ÉDITEUR **********
    if current_screen == "editor":
        ui_list = ui_editor_list
        button_list = button_editor_list
        # ---------- Contrôles de blocs ----------

        # Surbrillance control_selected_block
        if control_selected_block is not None:
            overlay = Overlay((control_selected_block.x, control_selected_block.y),
                            control_selected_block.angle,
                            (control_selected_block.a, control_selected_block.b))
        else:
            overlay = Overlay((0,0), 0, (1,1))

        # Selection d'un bloc
        for ui in ui_list:
            if ui.id == 2 and ui.hidden: # Seulement si ui edit pas ouverte
                for block in block_list:
                    if not is_mouse_on_button:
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


        # ------- Placement des blocs dans l'éditeur -----

        if not is_mouse_on_button:
            if left_pressed and mode == 2:
                match placing_block:
                    case "Mirror":
                        block_list.append(Mirror(screen.get_real_mouse_pos(), 0))
                    case "Plain Block":
                        block_list.append(PlainBlock(screen.get_real_mouse_pos(), 0))
                    case "Bifacial Mirror":
                        block_list.append(BifacialMirror(screen.get_real_mouse_pos(), 0))
                    case "Laser Generator":
                        lg_color = input("Color?: ")
                        for color in Color.COLORLIST:
                            if color["name"] == lg_color:
                                lg_color = color
                        t_id = int(input("Trigger ID?: "))
                        block_list.append(LaserGenerator(screen.get_real_mouse_pos(), 0, lg_color, t_id))
                    case "Mirror Cube":
                        block_list.append(MirrorCube(screen.get_real_mouse_pos(), 0))
                left_pressed = False
                did_object_moved = True


    # ********** BOUTONS **********

    # ---------- Clics boutons ----------

    was_mouse_on_button = is_mouse_on_button
    is_mouse_on_button = False
    for button in button_list:
        if not button.hidden:
            if button.is_point_in_block(
                screen.get_real_mouse_pos()):

                button.mouse_on = True
                is_mouse_on_button = True

                # Animation menu principal (besoin d'activer)
                if current_screen == "main_menu":
                    activated_trigger_list.append(button.id)

                if left_pressed:
                    button.click_changed(True)
                else:
                    button.click_changed(False)
            else:
                button.click_changed(False)
                button.mouse_on = False
            # print(type(button), button.value)

            if isinstance(button, TextEntryButton):
                if left_pressed and not button.is_point_in_block(
                        screen.get_real_mouse_pos()):
                    text_entry_selected = None
                    button.click_changed(None)
                elif button.selected:
                    text_entry_selected = button

    # Animation menu principal (besoin d'actualiser)
    if current_screen == "main_menu" and was_mouse_on_button == is_mouse_on_button:
        did_object_moved = True

    # ---------- Mise à jour des textes dans l'interface "EDIT" ----------
    for ui in ui_list:
        if ui.id == 2 and not ui.hidden:
            for text in text_list:
                for text_button in button_list:
                    for validation_button in button_list:
                        if text_button.id + 1 == text.id \
                          and text_button.id + 1 == validation_button.id \
                          and isinstance(text_button, TextEntryButton):
                            text.update_text(text_button.value)
                            if validation_button.value:
                                control_selected_block.set_attribute_with_edit_interface(text_button.id, text_button.value)

    # -------- Events Button --------

    for button in button_list:
        if button.value:
            # ÉDITEUR
            if current_screen == "editor":
                match button.id:
                    # Placement de blocs
                    case 1:
                        placing_block = "Mirror"
                    case 3:
                        placing_block = "Plain Block"
                    case 4:
                        placing_block = "Bifacial Mirror"
                    case 5:
                        placing_block = "Laser Generator"
                    case 6:
                        placing_block = "Mirror Cube"

                    # Changer de mode
                    case 2:
                        mode += 1
                        if mode == 3:
                            mode = 0
                        if mode != 0:
                            control_selected_block = None
                        elif mode != 2:
                            placing_block = None

                        # Changer la texture
                        match mode:
                            case 0:
                                button.set_image("assets/textures/control_mode.png")
                            case 1:
                                button.set_image("assets/textures/drag_mode.png")
                            case 2:
                                button.set_image("assets/textures/build_mode.png")
                    
                    case 7:
                        if control_selected_block is not None:
                            button.value = 0
                            button.hidden = True
                            attribute_button_id_list = control_selected_block.get_attribute_id_for_edit_interface()
                            for ui in ui_list:
                                if ui.id == 2:
                                    ui.hidden = False
                            for b in button_list:
                                if b.id == 100 or b.id in attribute_button_id_list:
                                    b.hidden = False
                            for t in text_list:
                                if t.id >= 100:
                                    t.hidden = False

                    case 8: # Bouton save
                        current_level.save()
                    
                    case 100:
                        button.value = 0
                        for ui in ui_list:
                            if ui.id == 2:
                                ui.hidden = True
                        for b in button_list:
                            if b.id >= 100:
                                b.hidden = True
                        for t in text_list:
                            if t.id >= 100:
                                t.hidden = True
            
            # MENU PRINCIPAL
            elif current_screen == "main_menu":
                match button.id:
                    case 1:
                        pass
                    case 2:
                        current_screen = "editor"
                        current_level = main_1
                        current_level.load()
                        block_list = current_level.block_list
                    case 3:
                        pass
                    case 4:
                        pass
                    case 5:
                        running = False

            left_pressed = False
            print("Button Clicked")
    
    for b in button_list:
        if current_screen == "editor":
            if b.id == 7:
                if mode == 0:
                    if control_selected_block is None:
                        b.hidden = True
                    else:
                        b.hidden = False
                else:
                    b.hidden = True
                
  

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
                    laser_list.append(Laser((block.generator_point.x, block.generator_point.y),
                                            block.angle, block.color, block.sidebc, 20000))

        waiting_lasers = []
        for laser in laser_list:
            previous_laser = laser

            redo = True
            while redo:
                redo = False

                added_lasers = previous_laser.test_collision(block_list) # Renvoie liste vide si pas de changement
                for added_laser in added_lasers:
                    waiting_lasers.append(added_laser)
                    # print(added_laser.angle)
                # print(added_lasers)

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
        
        screen.reset_surface()

        # ---------- Mise à jour des capteurs et blocs activables ----------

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

        activated_trigger_list = [0] # Liste réinitialisée

    # ---------- Rendu ----------

    # Fond
    screen.draw()

    # Grille
    if grid_visible:
        screen.draw_grid()

    # Lasers et blocs
    for laser in laser_list:
        laser.draw()
    screen.draw_lasers()

    for block in block_list:
            block.draw()

    # Overlay par-dessus
    overlay.draw()

    # UI, puis boutons, puis texte, puis fond
    for ui in ui_list:
        if not ui.hidden:
            ui.draw()
    for button in button_list:
        if not button.hidden:
            button.draw()
    for text in text_list:
        if not text.hidden:
            text.draw()
    screen.draw_borders()

    # Fenêtre actualisée
    pygame.display.flip()
    fps_text.update_text(new_text=f"FPS : {int(1 / dt)}")

# Nettoyage
current_level.save()
pygame.quit()
if drpc is not None:
    drpc.close()
