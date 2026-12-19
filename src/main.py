""" Jeu NSI """

# Imports
import json
from importlib import util
import pygame
import os

from objects.block_types import *
from objects.button import *
from objects.sound import Sound
from objects.laser import Laser
from objects.misc import Color, screen, to_absolute_path
from objects.level import Level, Room

# Initialisation pygame
pygame.init()

#region Initialisation objets
text_color = (255,255,255)

music1 = Sound("assets/sounds/music.mp3")
music2 = Sound("assets/sounds/music2.mp3")

laser_list = []
main_1 = Level("assets/main_levels/main_1.json")
main_2 = Level("assets/main_levels/main_2.json")
main_menu = Level("assets/main_menu.json")
# Charger le menu principal
current_level = main_menu # À modifier dynamiquement
current_level.load()
current_room = current_level.room_list[0]
index_current_room = 0
block_list = current_room.block_list

#endregion
#region UI et boutons menu principal
ui_main_menu_list = []
button_main_menu_list = [
    Button((809, 350), "assets/textures/play.png", (600, 100), id=1),
    Button((809, 500), "assets/textures/editor.png", (600, 100), id=2),
    Button((649, 650), "assets/textures/options.png", (275, 100), id=3),
    Button((969, 650), "assets/textures/credits.png", (275, 100), id=4),
    Button((809, 800), "assets/textures/quit.png", (600, 100), id=5)
]
#endregion

#region UI, boutons et menu jouer
level_path_list = os.listdir(to_absolute_path("assets/main_levels"))
level_list = []
for level_path in level_path_list:
    level_list.append(Level("assets/main_levels/" + level_path))

button_play_menu_list = [
    DraggableButton((1550, 150), "assets/textures/image.png", (50, 200), (150,850), id=-1),
    Button((1400,900), "assets/textures/checkmark.png", (100,100), id=-2, hidden=True)
]
text_play_menu_list = [
    Text((770,50), "No level selected", 50, text_color, outline=1, id=-1),
    Text((520,700), "", 20, text_color, id=-2)
]

for index, level in enumerate(level_list):
    level.load()
    button_play_menu_list.append(Button((300, 100 + 110*index), "assets/textures/image.png", (300, 100), id=index))
    text_play_menu_list.append(Text((200, 70 + 110*index), level.name, 50, text_color, id=index))

ui_play_menu_list = [UI((1000, 500), "assets/textures/image.png", (1000,1000), id=0)]
#endregion

#region UI, boutons et textes éditeur
ui_editor_list = [
    # Fond d'éditeur : n'a pas de comportement
    UI((810, 900), "assets/textures/editor_background.png", (1620, 220), id=1),
    UI((809, 400), "assets/textures/edit_interface.png", (1418, 700), id=2, hidden=True, priority=1)
    ]
button_editor_list = [
    # Boutons pour créer des objets
    Button((120, 900), "assets/textures/mirror_item.png", (90, 90), id=1, name="Mirror"),
    Button((220, 900), "assets/textures/plain_block_item.png", (90, 90), id=3, name="Plain Block"),
    Button((320, 900), "assets/textures/bifacial_mirror_item.png", (90, 90), id=4, name="Bifacial Mirror"),
    Button((420, 900), "assets/textures/laser_generator_item.png", (90, 90), id=5, name="Laser Generator"),
    Button((520, 900), "assets/textures/mirror_cube_item.png", (90, 90), id=6, name="Mirror Cube"),
    Button((620, 900), "assets/textures/sensor_item.png", (90, 90), id=9, name="Sensor"),
    Button((720, 900), "assets/textures/disappearing_block_item.png", (90, 90), id=10, name="Disappearing Block"),
    Button((820, 900), "assets/textures/moving_block_item.png", (90, 90), id=11, name="Moving Block"),
    Button((920, 900), "assets/textures/diamond_medium_item.png", (90, 90), id=12, name="Diamond Medium"),
    Button((1020, 900), "assets/textures/glass_medium_item.png", (90, 90), id=13, name="Glass Medium"),
    Button((1120, 900), "assets/textures/water_medium_item.png", (90, 90), id=14, name="Water Medium"),
    Button((1220, 900), "assets/textures/custom_medium_item.png", (90, 90), id=15, name="Custom Medium"),
    Button((1320, 900), "assets/textures/finish_block_item.png", (90, 90), id=16, name="Finish Block"),
    # Bouton pour switch de mode
    Button((1500, 900), "assets/textures/control_mode.png", (140, 140), id=2),
    # Bouton d'édition
    Button((1520, 80), "assets/textures/edit.png", (90, 90), id=7),
    Button((1520, 80), "assets/textures/back.png", (90, 90), id=100, hidden=True, priority=2),
    # Bouton save
    Button((80, 80), "assets/textures/save.png", (90, 90), id=8),
    # Bouton copier-coller
    Button((1520, 180), "assets/textures/copy_paste.png", (90, 90), id=17, hidden=True),
    # Bouton supprimer
    Button((1520, 280), "assets/textures/trash.png", (90, 90), id=22, hidden=True),
    # Créer une salle
    Button((80, 630), "assets/textures/add_room.png", (90, 90), id=18),
    Button((80, 730), "assets/textures/back_room.png", (90, 90), id=19),
    Button((180, 730), "assets/textures/next_room.png", (90, 90), id=20),
    Button((180, 630), "assets/textures/remove_room.png", (90, 90), id=21)
    ]
text_editor_list = [
    Text((10, 520), "Salle ", 50, text_color, id=1),
    Text((10, 520), "", 20, "black", "black", outline=1, id=2, hidden=True),
    Text((125, 105), "Position x:", 34, text_color, id=101, hidden=True, priority=1), # x
    Text((125, 155), "Position y:", 34, text_color, id=103, hidden=True, priority=1), # y
    Text((125, 205), "Direction:", 34, text_color, id=105, hidden=True, priority=1), # direction
    Text((125, 255), "Defined color:", 34, text_color, id=107, hidden=True, priority=1), # color
    Text((125, 305), "Trigger ID:", 34, text_color, id=109, hidden=True, priority=1), # trigger id
    Text((125, 355), "Size a:", 34, text_color, id=111, hidden=True, priority=1), # size a
    Text((125, 405), "Size b:", 34, text_color, id=113, hidden=True, priority=1), # size b
    Text((125, 455), "R color:", 34, text_color, id=115, hidden=True, priority=1), # r color
    Text((125, 505), "G color:", 34, text_color, id=117, hidden=True, priority=1), # g color
    Text((125, 555), "B color:", 34, text_color, id=119, hidden=True, priority=1), # b color
    Text((125, 605), "Cauchy's coefficient A:", 34, text_color, id=121, hidden=True, priority=1), # cauchy's coefficients[0]
    Text((125, 655), "Cauchy's coefficient B:", 34, text_color, id=123, hidden=True, priority=1), # cauchy's coefficients[1]
    Text((800, 105), "Position x2:", 34, text_color, id=125, hidden=True, priority=1), # coord2[0]
    Text((800, 155), "Position y2:", 34, text_color, id=127, hidden=True, priority=1), # coord2[1]
    Text((800, 205), "Blocked colors:", 34, text_color, id=129, hidden=True, priority=1), # blocked colors
    Text((800, 255), "Can be rotated:", 34, text_color, id=131, hidden=True, priority=1), # can be rotated
    Text((800, 305), "Axis direction:", 34, text_color, id=133, hidden=True, priority=1),
]
#endregion
# Logique de création de boutons se répète, donc automatisation :
for i in range(len(text_editor_list)):
    x = 618
    y = i * 50
    if i > 11:
        x = 1293
        y = (i - 12) * 50
    button_editor_list.append(TextEntryButton((x + 37, 130 + y), "assets/textures/text_box.png", (135, 45),
                                              id=(i+1) * 2 - 1 + 100, hidden=True, priority=3))
    button_editor_list.append(Button((x + 132, 130 + y), "assets/textures/checkmark.png",
                                     (45, 45), id=(i+1) * 2 + 100, hidden=True, priority=1))
    text_editor_list.append(Text((x - 20, 105 + y), "", 34, text_color, id=(i+1) * 2 + 100, hidden=True, priority=1),)
#region Textes constants
fps_text = Text((10, 10), "FPS : 0", 34, "black")
debug_text_list = [fps_text]

text_list = []

activated_trigger_list = [0] # Trigger 0 = TOUJOURS ACTIVÉ
overlay = Overlay((0,0), 0, (1,1))
# Initialisation UI
ui_list = ui_main_menu_list
button_list = button_main_menu_list

# Initialisation des variables
control_selected_block = None
old_selected_block = None
drag_selected_block = None
mode = 0 # Control : 0, Drag : 1, Build : 2
text_entry_selected = None
placing_block = None
do_object_moved = True
did_object_moved = False
is_mouse_on_button = False
current_screen = "main_menu"
is_overlay_reset = True
show_debug_screen = False
f1_activated = False
placing_help = False # Aide pour placer des blocs précisément
rotation_speed = 5
skip_drag_button = False

left_pressed = False
right_pressed = False
wheel = 0
scroll = 0

frame_counter = 0 # Compteur de frame pour ne pas afficher les FPS à chaque frame

fullscreen = False
grid_visible = False

# Horloge
clock = pygame.time.Clock()

# Boucle principale
running = True
#endregion
window_before_fullscreen = (screen.width, screen.height) # Définir la taille de la fenêtre pour le plein écran
try: # Ouvrir les paramètres
    with open(to_absolute_path("user/settings.json"), "r", encoding="utf-8") as f:
        settings = json.load(f)
        start_on_fullscreen = settings["fullscreen"]
        want_rpc = settings["rpc"]
        max_fps = settings["max-fps"]
except FileNotFoundError: # Créer un fichier de paramètres par défaut
    with open(to_absolute_path("user/settings.json"), "w", encoding="utf-8") as f:
        json.dump({"fullscreen": False, "rpc": False, "max-fps": 60}, f, indent=4)

# Initialisation Discord RPC
if util.find_spec("pypresence", package=None) and want_rpc:
    from objects.rich_presence import RPC
    drpc = RPC()
else:
    drpc = None

# Appliquer les paramètres
if start_on_fullscreen:
    fullscreen = True
    window_before_fullscreen = (screen.width, screen.height)
    desktop_size = pygame.display.get_desktop_sizes()[0]
    screen.width, screen.height = desktop_size[0], desktop_size[1]
    screen.window = pygame.display.set_mode((screen.width, screen.height), pygame.RESIZABLE
                                            | pygame.DOUBLEBUF)
    pygame.display.toggle_fullscreen()

# Fonctions

def update_zone_surfaces() -> None:
    """ Met à jour les surfaces en mémoire des éléments """
    for block in block_list:
        block.update_surface()
    for button in button_list:
        button.update_surface()
    for ui in ui_list:
        ui.update_surface()
    for text in text_list:
        text.update_surface()
    overlay.update_surface()
update_zone_surfaces()

def change_current_screen(new_screen: str, new_ui_list: list[UI],
                          new_button_list: list[Button], new_text_list: list[Text]|None = None, new_level: Level | None = None, new_background_path:str|None=None) -> None:
    """ Change l'écran et le niveau chargé """
    # Variables globales
    global current_screen, current_room, index_current_room, current_level, block_list, ui_list, button_list, text_list

    if new_text_list is None:
        new_text_list = []

    if new_level is not None:
        current_level = new_level
        current_level.load()
        current_room = current_level.room_list[0]
        index_current_room = 0
        block_list = current_room.block_list
        screen.set_background(current_level.room_list[0].background_path)
    else:
        current_level = None
        current_room = None
        block_list = []

    if new_background_path is not None:
        screen.set_background(new_background_path)

    current_screen = new_screen

    ui_list = new_ui_list[:]
    button_list = new_button_list[:]
    text_list = new_text_list[:]
    update_zone_surfaces()

# ---------- Boucle principale ----------
while running:
    # Delta time en secondes (aled c de la physique)
    dt = clock.tick(max_fps) / 1000.0

    frame_counter += 1 # frame counter entre 1 et 10 pour le FPS counter
    if frame_counter > 10:
        frame_counter = 0
    wheel = 0

    # ********** ÉVÉNEMENTS **********
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.VIDEORESIZE:
            screen.update_size()
            update_zone_surfaces()
            screen.update_surfaces()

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
                    control_selected_block.set_position((control_selected_block.x + 64, control_selected_block.y))
                    do_object_moved = True
                if event.key == pygame.K_q and control_selected_block is not None:
                    control_selected_block.set_position((control_selected_block.x - 64, control_selected_block.y))
                    do_object_moved = True
                if event.key == pygame.K_z and control_selected_block is not None:
                    control_selected_block.set_position((control_selected_block.x, control_selected_block.y - 64))
                    do_object_moved = True
                if event.key == pygame.K_s and control_selected_block is not None:
                    control_selected_block.set_position((control_selected_block.x, control_selected_block.y + 64))
                    do_object_moved = True

                # Tourner un bloc (control)
                if event.key == pygame.K_a and control_selected_block is not None:
                    control_selected_block.set_direction((control_selected_block.direction + 45))
                    do_object_moved = True
                if event.key == pygame.K_e and control_selected_block is not None:
                    control_selected_block.set_direction((control_selected_block.direction - 45))
                    do_object_moved = True
                if event.key == pygame.K_c and control_selected_block is not None:
                    control_selected_block.set_direction(0)
                    do_object_moved = True

                # Debug screen
                if event.key == pygame.K_F3:
                    show_debug_screen = not show_debug_screen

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
                    update_zone_surfaces()
                
                # Aligner
                if event.key == pygame.K_SPACE: # Aide pour placer des blocs toggle
                    placing_help = not placing_help
                
                # Faire disparaître l'UI build_mode
                if current_screen == "editor":
                    if event.key == pygame.K_F1:
                        f1_activated = not f1_activated
                        if not f1_activated:
                            for ui in ui_list:
                                if ui.id == 1:
                                    ui.hidden = True
                            for button in button_list:
                                if 1 <= button.id <= 16:
                                    button.hidden = True
                        else:
                            for ui in ui_list:
                                if ui.id == 1:
                                    ui.hidden = False
                            for button in button_list:
                                if 1 <= button.id <= 16:
                                    button.hidden = False

                # Afficher la grille
                if current_screen == "editor":
                    if event.key == pygame.K_LALT:
                        grid_visible = not grid_visible

                # ECHAP
                if event.key == pygame.K_ESCAPE:
                    if current_screen == "play_menu":
                        for b in button_list:
                            if b.id == -2:
                                b.hidden = True
                        for text in text_list:
                            match text.id:
                                case -1:
                                    text.update_text("No level selected")
                                case -2:
                                    text.update_text("")
                        chosen_level = None

                    # Retour au menu principal
                    if current_screen == "editor" or current_screen == "play_menu":
                        overlay.set_attributes((0,0), 0, (1,1))
                        is_overlay_reset = True
                        if current_level is not None:
                            current_level.save()
                        change_current_screen("main_menu", ui_main_menu_list, button_main_menu_list, [], main_menu)
                        screen.set_caption()
                        grid_visible = False
                        do_object_moved = True

                    # Retour au play_menu
                    if current_screen == "play":
                        overlay.set_attributes((0,0), 0, (1,1))
                        is_overlay_reset = True
                        change_current_screen("play_menu", ui_play_menu_list, button_play_menu_list, text_play_menu_list, new_background_path="assets/textures/play_menu_background.png")
                        screen.set_caption()
                        grid_visible = False
                        do_object_moved = True

                # Changer de mode
                # Control : 0, Drag : 1, Build : 2
                if current_screen == "editor":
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
                    do_object_moved = True
            
            # Gérer la vitesse de rotation drag
            if current_screen == "editor" or "play":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_LCTRL:
                        rotation_speed = 1
                if event.type == pygame.KEYUP:
                    if event.key == pygame.K_LCTRL:
                        rotation_speed = 5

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

        # Molette
        if event.type == pygame.MOUSEWHEEL:
            wheel = event.y


    # ********** INTERACTIONS ÉDITEUR **********
    if current_screen == "editor":
        # ---------- Contrôles de blocs ----------

        # Surbrillance control_selected_block
        if control_selected_block is not None and \
        (old_selected_block != control_selected_block or do_object_moved):
            old_selected_block = control_selected_block
            overlay.set_attributes((control_selected_block.x, control_selected_block.y),
                            control_selected_block.direction,
                            (control_selected_block.a, control_selected_block.b))
            is_overlay_reset = False
        else:
            if not is_overlay_reset and control_selected_block is None:
                overlay.set_attributes((0,0), 0, (1,1))
                is_overlay_reset = True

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
                                old_selected_block = None
    
    if current_screen == "editor":
        # Appliquer le drag
        if drag_selected_block is not None:
            if left_pressed:
                drag_selected_block.set_position(screen.get_real_mouse_pos())
                do_object_moved = True
            if right_pressed:
                drag_selected_block.set_direction(drag_selected_block.direction + rotation_speed)
                do_object_moved = True
    
    # Drag play
    if current_screen == "play":
        
        for block in block_list:
            if not is_mouse_on_button:
                if left_pressed or right_pressed:
                    if block.is_point_in_block(
                            screen.get_real_mouse_pos()):
                        if drag_selected_block is None:
                            drag_selected_block = block

        # Appliquer le drag
        if drag_selected_block is not None:
            if left_pressed and drag_selected_block.line is not None:
                if drag_selected_block.line.slope is not None:
                    x = screen.get_real_mouse_pos()[0]
                    y = drag_selected_block.line.slope * x + drag_selected_block.line.y_intercept
                else:
                    y = screen.get_real_mouse_pos()[1]
                    x = drag_selected_block.line.y_intercept
                if drag_selected_block.line.is_in_range(x, y):
                    drag_selected_block.set_position((x, y))
                    do_object_moved = True
            if right_pressed and drag_selected_block.can_be_rotated:
                drag_selected_block.set_direction(drag_selected_block.direction + rotation_speed)
                do_object_moved = True

    if current_screen == "editor":
        # ------- Placement des blocs dans l'éditeur -----
        #region Placement des blocs
        if not is_mouse_on_button:
            if left_pressed and mode == 2:
                match placing_block:
                    case "Mirror":
                        block_list.append(Mirror(screen.get_real_mouse_pos(placing_help=placing_help), 0))
                    case "Plain Block":
                        block_list.append(PlainBlock(screen.get_real_mouse_pos(placing_help=placing_help), 0))
                    case "Bifacial Mirror":
                        block_list.append(BifacialMirror(screen.get_real_mouse_pos(placing_help=placing_help), 0))
                    case "Laser Generator":
                        block_list.append(LaserGenerator(screen.get_real_mouse_pos(placing_help=placing_help), 0, Color.RED, 0))
                    case "Mirror Cube":
                        block_list.append(MirrorCube(screen.get_real_mouse_pos(placing_help=placing_help), 0))
                    case "Sensor":
                        block_list.append(Sensor(screen.get_real_mouse_pos(placing_help=placing_help), 0, 1))
                    case "Disappearing Block":
                        block_list.append(DisappearingBlock(screen.get_real_mouse_pos(placing_help=placing_help), 0, 1))
                    case "Moving Block":
                        block_list.append(MovingBlock(screen.get_real_mouse_pos(placing_help=placing_help), (0, 0), 0, 1))
                    case "Diamond Medium":
                        block_list.append(DiamondMedium(screen.get_real_mouse_pos(placing_help=placing_help), 0, (100, 100)))
                    case "Glass Medium":
                        block_list.append(GlassMedium(screen.get_real_mouse_pos(placing_help=placing_help), 0, (100, 100)))
                    case "Water Medium":
                        block_list.append(WaterMedium(screen.get_real_mouse_pos(placing_help=placing_help), 0, (100, 100)))
                    case "Custom Medium":
                        block_list.append(OpticalMedium(screen.get_real_mouse_pos(placing_help=placing_help), 0, (100, 100), (255, 20, 20), (1.5, 3e-14), [])) # Valeurs par défaut un peu random mais j'ai pas d'ordre d'idée
                    case "Finish Block":
                        block_list.append(FinishBlock(screen.get_real_mouse_pos(placing_help=placing_help), 0, (120, 120)))
                do_object_moved = True
                left_pressed = False
        #endregion

    # ********** BOUTONS **********
    #region Boutons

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
            button.update_surface()
            # print(type(button), button.value)

            if isinstance(button, TextEntryButton):
                if left_pressed and not button.is_point_in_block(
                        screen.get_real_mouse_pos()):
                    text_entry_selected = None
                    button.click_changed(None)
                elif button.selected:
                    text_entry_selected = button

    # Animation menu principal (besoin d'actualiser)
    if current_screen == "main_menu" and was_mouse_on_button:
        do_object_moved = True

    # Menu play scrolling
    if current_screen == "play_menu":
        scroll += wheel * 50
        if scroll > 0:
            scroll = 0
        elif scroll < -((len(button_list)-2) * 110 + 100 - 900):
            scroll = -((len(button_list)-2) * 110 + 100 - 900)

        if ((len(button_list)-2) * 110 + 100 - 900) >= 1000:
            # Scrolling bloqué lorsqu'il y a trop peu de niveaux
            for button in button_list:
                if button.id >= 0:
                    button.set_position((button.x, scroll + 100 + 110 * button.id))
                if button.id == -1 and not skip_drag_button:
                    button.set_position((button.x, button.line.start.y - scroll / ((len(button_list)-2) * 110 + 100 - 900) * (button.line.end.y-button.line.start.y)))
            skip_drag_button = False
            for text in text_list:
                text.coord = (text.coord[0], scroll + 70 + 110 * text.id)

    # ---------- Mise à jour des textes dans l'interface "EDIT" ----------

    if current_screen == "editor":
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
                                    do_object_moved = True

    # -------- Info-bulles bouton --------

    for text in text_list:
        if current_screen == "editor":
            if text.id == 2:
                text.hidden = True
                for button in button_list:
                    if button.is_point_in_block(screen.get_real_mouse_pos()):
                        if 1 <= button.id <= 16 and button.id != 2:
                            text.update_text(button.name)
                            text.coord = (screen.get_real_mouse_pos()[0]+20, screen.get_real_mouse_pos()[1]+20)
                            text.hidden = False

    # -------- Events Button --------

    for button in button_list:
        if button.value:
            # ÉDITEUR
            if current_screen == "editor":
                match button.id:
                    #region Placement de blocs
                    case 1|3|4|5|6|9|10|11|12|13|14|15|16:
                        placing_block = button.name
                    #endregion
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
                            attribute_button_id_list, attribute_dict = (
                                control_selected_block.get_attribute_id_for_edit_interface())
                            for ui in ui_list:
                                if ui.id == 2:
                                    ui.hidden = False
                            for b in button_list:
                                if b.id == 100 or b.id in attribute_button_id_list:
                                    b.hidden = False
                                    if b.id % 2 == 1:
                                        b.value = str(attribute_dict[b.id])
                            for t in text_list:
                                if t.id >= 100:
                                    t.hidden = False
                        left_pressed = False

                    case 8: # Bouton save
                        current_level.save()
                        left_pressed = False

                    case 17: # Bouton de Copy-Paste
                        block_list.append(control_selected_block.copy())
                        left_pressed = False
                        
                    case 18: # Ajout salle
                        current_level.room_list.append(Room([], "assets/textures/fond.png"))
                        for text in text_list:
                            if text.id == 1:
                                text.update_text(f"Salle {index_current_room+1}/{len(current_level.room_list)}", "white", "black", None, 40, 1)
                        left_pressed = False
                    
                    case 19: # Salle précédente
                        if not index_current_room-1 < 0:
                            do_object_moved = True
                            index_current_room -= 1
                            current_room = current_level.room_list[index_current_room]
                            block_list = current_room.block_list
                            screen.set_background(current_level.room_list[index_current_room].background_path)

                            for text in text_list:
                                if text.id == 1:
                                    text.update_text(f"Room {index_current_room+1}/{len(current_level.room_list)}", "white", "black", None, 40, 1)
                        left_pressed = False
                    
                    case 20: # Salle suivante
                        if len(current_level.room_list) > index_current_room+1:
                            do_object_moved = True
                            index_current_room += 1
                            current_room = current_level.room_list[index_current_room]
                            block_list = current_room.block_list
                            screen.set_background(current_level.room_list[index_current_room].background_path)

                            for text in text_list:
                                if text.id == 1:
                                    text.update_text(f"Room {index_current_room+1}/{len(current_level.room_list)}", "white", "black", None, 40, 1)
                        left_pressed = False

                    case 21: # Suppr salle actuelle
                        if len(current_level.room_list) > 1:
                            current_level.room_list.pop(index_current_room)
                            if index_current_room == 0:
                                index_current_room += 1
                            else:
                                index_current_room -= 1

                            do_object_moved = True
                            current_room = current_level.room_list[index_current_room]
                            block_list = current_room.block_list
                            screen.set_background(current_level.room_list[index_current_room].background_path)

                            for text in text_list:
                                if text.id == 1:
                                    text.update_text(f"Room {index_current_room+1}/{len(current_level.room_list)}", "white", "black", None, 40, 1)
                        left_pressed = False

                    case 22: # Bouton supprimer objet
                        if control_selected_block is not None:
                            block_list.remove(control_selected_block)
                            control_selected_block = None
                            do_object_moved = True
                        left_pressed = False
                        button.value = False
                    
                    case 100:
                        button.value = 0
                        for ui in ui_list:
                            if ui.id == 2:
                                ui.hidden = True
                        for b in button_list:
                            if b.id >= 100:
                                b.hidden = True
                                if b.id % 2 == 1:
                                    b.value = ""
                        for t in text_list:
                            if t.id >= 100:
                                t.hidden = True
                        left_pressed = False
            
            # MENU PRINCIPAL
            elif current_screen == "main_menu":
                match button.id:
                    case 1:
                        change_current_screen("play_menu", ui_play_menu_list, button_play_menu_list, text_play_menu_list, new_background_path="assets/textures/play_menu_background.png")
                        screen.set_caption("Browsing play menus")
                    case 2:
                        change_current_screen("editor", ui_editor_list, button_editor_list, text_editor_list, main_2)
                        screen.set_caption("Editing " + current_level.name)
                        for text in text_list:
                            if text.id == 1:
                                text.update_text(f"Room {index_current_room+1}/{len(current_level.room_list)}", "white", "black", None, 40, 1)
                    case 3:
                        ...
                    case 4:
                        ...
                    case 5:
                        running = False

            # MENU JOUER
            elif current_screen == "play_menu":
                match button.id:
                    case button.id if button.id >= 0:
                        chosen_level = level_list[button.id]
                        for b in button_list:
                            if b.id == -2:
                                b.hidden = False
                        for text in text_list:
                            match text.id:
                                case -1:
                                    text.update_text(chosen_level.name)
                                case -2:
                                    text.update_text(chosen_level.description)
                    case -1:
                        if button.mouse_on and left_pressed:
                            scroll = ((button.line.start.y - button.y) / (button.line.end.y - button.line.start.y) * ((len(button_list)-2) * 110 + 100 - 900))
                            skip_drag_button = True
                    case -2:
                        for b in button_list:
                            if b.id == -2:
                                b.hidden = True
                        for text in text_list:
                            match text.id:
                                case -1:
                                    text.update_text("No level selected")
                                case -2:
                                    text.update_text("")
                        change_current_screen("play", [], [], [], chosen_level)
                        screen.set_caption("Playing " + current_level.name)
                        chosen_level = None
                        button.value = False


    for b in button_list:
        if current_screen == "editor":
            if b.id == 7 or b.id == 17 or b.id == 22:
                if mode == 0:
                    if control_selected_block is None:
                        b.hidden = True
                    else:
                        b.hidden = False
                else:
                    b.hidden = True
    #endregion

    # ********** MISES À JOUR **********
    #region Mises à jour
    if current_level is not None:
        if do_object_moved or did_object_moved:
            did_object_moved = do_object_moved # Laisse 1 image supplémentaire actualisée après arrêt de mouvement
            do_object_moved = False
            screen.update_surfaces()

            # ---------- Mise à jour des lasers ----------

            laser_list = [] # Liste réinitialisée

            # Pointeur laser
            for block in block_list:
                if isinstance(block, LaserGenerator):
                    if block.trigger_id in activated_trigger_list:
                        # Intensité lumineuse d'un laser de thérapie photothermique estimée autour des 20 000 W/m²
                        laser_list.append(Laser((block.generator_point.x, block.generator_point.y),
                                                block.direction, block.color, block.sidebc, 20000))

            waiting_lasers = []
            for laser in laser_list:
                previous_laser = laser

                redo = True
                while redo:
                    redo = False

                    added_lasers = previous_laser.test_collision(block_list) # Renvoie liste vide si pas de changement
                    for added_laser in added_lasers:
                        waiting_lasers.append(added_laser)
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
                        
                        # if current_screen == "editor":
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
                    
                    block.update_surface()

                    if block.activated:
                        if not block.trigger_id in activated_trigger_list:
                            activated_trigger_list.append(block.trigger_id)            

            for block in block_list:
                # Bloc activable
                if isinstance(block, TriggerableBlock):
                    block.activate(activated_trigger_list)

            if 999 in activated_trigger_list:
                if len(current_level.room_list) > index_current_room+1:
                    do_object_moved = True
                    index_current_room += 1
                    current_room = current_level.room_list[index_current_room]
                    block_list = current_room.block_list
                    screen.set_background(current_level.room_list[index_current_room].background_path)

    #endregion
    # ---------- Rendu ----------
    #region Rendu

    # Fond
    screen.draw()
    
    if current_level is not None:
        # Grille
        if grid_visible:
            screen.draw_grid()

        # Lasers et blocs
        screen.reset_surface()
        for laser in laser_list:
            laser.draw()
        screen.draw_lasers()

        for block in block_list:
            block.draw()

        # Overlay par-dessus que si un bloc est sélectionné
        if control_selected_block is not None:
            overlay.draw()
            # print(overlay.x, overlay.y)

    # UI, puis boutons, puis texte, puis texte de debug, puis bordures
    draw_list = []
    temp_draw_list = ui_list[:] + button_list[:] + text_list[:]
    
    min = 0
    for element in temp_draw_list:
        if element.priority < min:
            min = element.priority

    while len(temp_draw_list) != 0:
        for element in temp_draw_list[:]:
            if element.priority == min:
                draw_list.append(element)
                temp_draw_list.remove(element)
        min += 1
 

    for element in draw_list:
        if not element.hidden:
            element.draw()

    for debug_text in debug_text_list:
        if show_debug_screen:
            debug_text.draw()
    screen.draw_borders()
    #endregion

    # Fenêtre actualisée
    pygame.display.flip()
    if frame_counter == 0: # Compteur de FPS toutes les 10 frames pour pas faire trop laguer
        fps_text.update_text(new_text=f"FPS : {int(round((1 / dt), 0))}")

# Nettoyage
if current_level is not None and current_screen != "play":
    current_level.save()
pygame.quit()
if drpc is not None:
    drpc.close()
