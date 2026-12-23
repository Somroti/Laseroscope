""" Jeu NSI """

# Imports
import json
from importlib import util
import os
from xmlrpc.client import FastMarshaller
import pygame

from objects.block_types import *
from objects.button import *
from objects.sound import Sound
from objects.laser import Laser
from objects.misc import Color, screen, to_absolute_path
from objects.level import Level, Room
from objects.guy import Guy

# Initialisation pygame
pygame.init()

#region Initialisation objets
text_color = (255,255,255)

music1 = Sound("assets/sounds/music.mp3")
music2 = Sound("assets/sounds/music2.mp3")

main_1 = Level("assets/main_levels/main_1.json")
main_2 = Level("assets/main_levels/main_2.json")
main_menu = Level("assets/main_menu.json")
# Charger le menu principal
screen.current_level = main_menu # À modifier dynamiquement
screen.current_level.load()
screen.current_room = screen.current_level.room_list[0]
screen.index_current_room = 0
screen.block_list = screen.current_room.block_list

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

button_play_menu_list = []
ui_play_menu_list = []
text_play_menu_list = []
button_editor_menu_list = []
ui_editor_menu_list = []
text_editor_menu_list = []


def reload_play_editor_menus_ui():
    """Recharge les listes de ui & co pour les menus éditeur et jouer"""
    global button_play_menu_list, button_editor_menu_list, ui_play_menu_list, ui_editor_menu_list, text_play_menu_list, text_editor_menu_list

    screen.main_level_list, screen.created_level_list = [], []

    main_level_path_list = os.listdir(to_absolute_path("assets/main_levels"))
    for level_path in main_level_path_list:
        screen.main_level_list.append(Level("assets/main_levels/" + level_path))

    created_level_path_list = os.listdir(to_absolute_path("user/created_levels"))
    for level_path in created_level_path_list:
        screen.created_level_list.append(Level("user/created_levels/" + level_path))

    #region UI, boutons et menu jouer
    button_play_menu_list = [
        DraggableButton((1550, 150), "assets/textures/scroll_bar.png", (50, 200), (150,850), id=-1),
        Button((1400,900), "assets/textures/checkmark.png", (100,100), id=-2, hidden=True),
        Button((80, 80), "assets/textures/back_arrow.png", (90, 90), id=-100)
    ]
    text_play_menu_list = [
        Text((570,50), "No level selected", 50, text_color, outline=1, id=-1, max_length=28),
        Text((520,700), "", 20, text_color, id=-2),
        Text((520,720), "", 20, text_color, id=-3),
        Text((520,740), "", 20, text_color, id=-4),
        Text((520,760), "", 20, text_color, id=-5),
        Text((150, 70), "Main levels", 50, text_color, id=0),
        Text((150, 70 + 110*(len(screen.main_level_list)+1)), "Your levels", 50, text_color, id=len(screen.main_level_list)+1)
    ]

    for i, level in enumerate(screen.main_level_list):
        index = i + 1
        level.load()
        button_play_menu_list.append(Button((300, 100 + 110*index), "assets/textures/level_name_ui.png", (300, 100), id=index))
        text_play_menu_list.append(Text((165, 70 + 110*index), level.name, 50, text_color, id=index, max_length=9))

    for i, level in enumerate(screen.created_level_list):
        index = i + len(screen.main_level_list)+2
        level.load()
        button_play_menu_list.append(Button((300, 100 + 110*index), "assets/textures/level_name_ui.png", (300, 100), id=index))
        text_play_menu_list.append(Text((165, 70 + 110*index), level.name, 50, text_color, id=index, max_length=9))

    ui_play_menu_list = [
        UI((1000, 500), "assets/textures/image.png", (1000,1000), id=0),
        UI((1000, 400), "assets/textures/image.png", (400,400), id=1, hidden=True)
    ]
    #endregion

    #region UI, boutons et textes menu éditeur
    button_editor_menu_list = [
        DraggableButton((1550, 150), "assets/textures/scroll_bar.png", (50, 200), (150,850), id=-1),
        Button((1400,900), "assets/textures/checkmark.png", (100,100), id=-2, hidden=True),
        Button((80, 80), "assets/textures/back_arrow.png", (90, 90), id=-100),
        TextEntryButton((1000, 80), "assets/textures/text_box.png", (900, 60), id=-3, hidden=True),
        TextEntryButton((1000, 750), "assets/textures/text_box.png", (980, 100), id=-4, hidden=True),
        TextEntryButton((1000, 650), "assets/textures/text_box.png", (300, 50), id=-5, hidden=True),
        Button((1250, 900), "assets/textures/red_trash.png", (100, 100), id=-6, hidden=True),  # Supprimer un niveau
        Button((300, 100 + 110*(len(screen.created_level_list)+1)), "assets/textures/create_level.png", (100, 100), id=len(screen.created_level_list)+1)
    ]
    text_editor_menu_list = [
        Text((570,50), "No level selected", 50, text_color, outline=1, id=-1, max_length=28),
        Text((520,700), "", 20, text_color, id=-2),
        Text((520,720), "", 20, text_color, id=-3),
        Text((520,740), "", 20, text_color, id=-4),
        Text((520,760), "", 20, text_color, id=-5),
        Text((860,635), "", 20, text_color, id=-6, max_length=24),
        Text((150, 70), "Your levels", 50, text_color, id=0)
    ]

    for i, level in enumerate(screen.created_level_list):
        index = i + 1
        level.load()
        button_editor_menu_list.append(Button((300, 100 + 110*index), "assets/textures/level_name_ui.png", (300, 100), id=index))
        text_editor_menu_list.append(Text((165, 70 + 110*index), level.name, 50, text_color, id=index, max_length=9))

    ui_editor_menu_list = [
        UI((1000, 500), "assets/textures/image.png", (1000,1000), id=0),
        UI((1000, 400), "assets/textures/image.png", (400,400), id=1, hidden=True)
    ]
    #endregion
reload_play_editor_menus_ui()

#region UI, boutons et textes éditeur
ui_editor_list = [
    # Fond d'éditeur : n'a pas de comportement
    UI((810, 900), "assets/textures/editor_background.png", (1620, 220), id=1),
    UI((809, 400), "assets/textures/edit_interface.png", (1418, 700), id=2, hidden=True, layer=1)
    ]
button_editor_list = [
    # Retour
    Button((80, 80), "assets/textures/back_arrow.png", (90, 90), id=-100),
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
    Button((1520, 80), "assets/textures/back.png", (90, 90), id=100, hidden=True, layer=2),
    # Bouton save
    Button((80, 180), "assets/textures/save.png", (90, 90), id=8),
    # Bouton copier-coller
    Button((1520, 180), "assets/textures/copy_paste.png", (90, 90), id=17, hidden=True),
    # Bouton supprimer
    Button((1520, 280), "assets/textures/trash.png", (90, 90), id=22, hidden=True),
    # Salles
    Button((80, 630), "assets/textures/add_room.png", (90, 90), id=18),
    Button((80, 730), "assets/textures/back_room.png", (90, 90), id=19),
    Button((180, 730), "assets/textures/next_room.png", (90, 90), id=20),
    Button((180, 630), "assets/textures/remove_room.png", (90, 90), id=21),
    ]
text_editor_list = [
    Text((20, 520), "Room ", 50, text_color, id=1, max_length=9),
    Text((10, 520), "", 20, "black", "black", outline=1, id=2, hidden=True),
    Text((125, 105), "Position x:", 34, text_color, id=101, hidden=True, layer=1), # x
    Text((125, 155), "Position y:", 34, text_color, id=103, hidden=True, layer=1), # y
    Text((125, 205), "Direction:", 34, text_color, id=105, hidden=True, layer=1), # direction
    Text((125, 255), "Defined color:", 34, text_color, id=107, hidden=True, layer=1), # color
    Text((125, 305), "Trigger ID:", 34, text_color, id=109, hidden=True, layer=1), # trigger id
    Text((125, 355), "Size a:", 34, text_color, id=111, hidden=True, layer=1), # size a
    Text((125, 405), "Size b:", 34, text_color, id=113, hidden=True, layer=1), # size b
    Text((125, 455), "R color:", 34, text_color, id=115, hidden=True, layer=1), # r color
    Text((125, 505), "G color:", 34, text_color, id=117, hidden=True, layer=1), # g color
    Text((125, 555), "B color:", 34, text_color, id=119, hidden=True, layer=1), # b color
    Text((125, 605), "Cauchy's coefficient A:", 34, text_color, id=121, hidden=True, layer=1), # cauchy's coefficients[0]
    Text((125, 655), "Cauchy's coefficient B:", 34, text_color, id=123, hidden=True, layer=1), # cauchy's coefficients[1]
    Text((800, 105), "Position x2:", 34, text_color, id=125, hidden=True, layer=1), # coord2[0]
    Text((800, 155), "Position y2:", 34, text_color, id=127, hidden=True, layer=1), # coord2[1]
    Text((800, 205), "Blocked colors:", 34, text_color, id=129, hidden=True, layer=1), # blocked colors
    Text((800, 255), "Can be rotated:", 34, text_color, id=131, hidden=True, layer=1), # can be rotated
    Text((800, 305), "Axis direction:", 34, text_color, id=133, hidden=True, layer=1),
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
                                              id=(i+1) * 2 - 1 + 100, hidden=True, layer=3))
    button_editor_list.append(Button((x + 132, 130 + y), "assets/textures/checkmark.png",
                                     (45, 45), id=(i+1) * 2 + 100, hidden=True, layer=1))
    text_editor_list.append(Text((x - 20, 105 + y), "", 34, text_color, id=(i+1) * 2 + 100, hidden=True, layer=1, max_length=6))
#region Textes constants
fps_text = Text((10, 10), "FPS : 0", 34, "black")
debug_text_list = [fps_text]

# Initialisation UI
screen.ui_list = ui_main_menu_list
screen.button_list = button_main_menu_list

screen.overlay = Overlay((0,0), 0, (1,1))
screen.guy = Guy((1418, 800),(309,400))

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
is_overlay_reset = True
show_debug_screen = False
f1_activated = False
placing_help = False # Aide pour placer des blocs précisément
rotation_speed = 5
skip_drag_button = False
chosen_level = None
can_user_interact = True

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
    screen.drpc = RPC()

# Appliquer les paramètres
if start_on_fullscreen:
    fullscreen = True
    window_before_fullscreen = (screen.width, screen.height)
    desktop_size = pygame.display.get_desktop_sizes()[0]
    screen.width, screen.height = desktop_size[0], desktop_size[1]
    screen.window = pygame.display.set_mode((screen.width, screen.height), pygame.RESIZABLE
                                            | pygame.DOUBLEBUF)
    pygame.display.toggle_fullscreen()

screen.update_zone_surfaces()
def go_back():
    global is_overlay_reset, grid_visible, do_object_moved, chosen_level
    screen.overlay.set_attributes((0,0), 0, (1,1))
    is_overlay_reset = True
    grid_visible = False
    do_object_moved = True

    if screen.current_screen in ("play_menu", "editor_menu"):
        for ui in screen.ui_list:
            if ui.id == 1:
                ui.hidden = True
        for b in screen.button_list:
            if b.id in (-2,-3,-4,-5,-6):
                b.hidden = True
        for text in screen.text_list:
            match text.id:
                case -1:
                    text.update_text("No level selected")
                case -2|-3|-4|-5:
                    text.update_text("")
        chosen_level = None

    # Retour au menu principal
    if screen.current_screen in ("play_menu", "editor_menu"):
        screen.change_current_screen("main_menu", ui_main_menu_list, button_main_menu_list, [], main_menu)
        screen.set_caption()

    # Retour au play_menu
    if screen.current_screen == "play":
        screen.change_current_screen("play_menu", ui_play_menu_list, button_play_menu_list, text_play_menu_list, new_background_path="assets/textures/play_menu_background.png")
        screen.set_caption("Browsing play menus")

    # Retour au editor_menu
    if screen.current_screen == "editor":
        screen.change_current_screen("editor_menu", ui_editor_menu_list, button_editor_menu_list, text_editor_menu_list, new_background_path="assets/textures/editor_menu_background.png")
        screen.set_caption("Browsing editor menus")

# ---------- Boucle principale ----------
while running:
    # Delta time en secondes (aled c de la physique)
    dt = clock.tick(max_fps) / 1000.0

    # Actualise l'horloge de guy
    screen.guy.update_clock()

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
            screen.update_zone_surfaces()
            screen.update_surfaces()

        # ---------- Détections des touches ----------
        if not text_entry_selected:
            if event.type == pygame.KEYDOWN:
                # ENTRÉE
                if event.key == pygame.K_RETURN:
                    if screen.guy.is_speaking:
                        screen.guy.skip_speaking()
                    else:
                        if not screen.guy.pass_to_next_speaking():
                            can_user_interact = True

            if can_user_interact:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_1:
                        music1.play(10)
                    if event.key == pygame.K_2:
                        music1.stop()
                    if event.key == pygame.K_3:
                        music2.play()
                    if event.key == pygame.K_4:
                        music2.stop()
                    if event.key == pygame.K_5:
                        screen.guy.add_to_queue("Salut toi ^^", state="normal")
                        screen.guy.add_to_queue("Je sais où tu habites JE SAIS OÙ TU HABITES", state="horror")
                        screen.guy.add_to_queue("JE SAIS OÙ TU HABITES !!!!", "red", state="horror")
                        screen.guy.add_to_queue("JE...", "red", state="horror", font="assets/fonts/blood.ttf")
                        screen.guy.add_to_queue("...SAIS...", "red", state="horror", font="assets/fonts/blood.ttf")
                        screen.guy.add_to_queue("...OÙ...", "red", state="horror", font="assets/fonts/blood.ttf")
                        screen.guy.add_to_queue("...TU...", "red", state="horror", font="assets/fonts/blood.ttf")
                        screen.guy.add_to_queue("...HABITES !", "red", state="horror", font="assets/fonts/blood.ttf")
                        can_user_interact = False

                    # Translater un bloc (control)
                    if (event.key == pygame.K_d or event.key == pygame.K_RIGHT) and control_selected_block is not None:
                        control_selected_block.set_position((control_selected_block.x + 64, control_selected_block.y))
                        do_object_moved = True
                    if (event.key == pygame.K_q or event.key == pygame.K_LEFT) and control_selected_block is not None:
                        control_selected_block.set_position((control_selected_block.x - 64, control_selected_block.y))
                        do_object_moved = True
                    if (event.key == pygame.K_z or event.key == pygame.K_UP) and control_selected_block is not None:
                        control_selected_block.set_position((control_selected_block.x, control_selected_block.y - 64))
                        do_object_moved = True
                    if (event.key == pygame.K_s or event.key == pygame.K_DOWN) and control_selected_block is not None:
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
                        screen.update_zone_surfaces()
                    
                    # Aligner
                    if event.key == pygame.K_SPACE: # Aide pour placer des blocs toggle
                        placing_help = not placing_help
                    
                    # Faire disparaître l'UI build_mode
                    if screen.current_screen == "editor":
                        if event.key == pygame.K_F1:
                            f1_activated = not f1_activated
                            if not f1_activated:
                                for ui in screen.ui_list:
                                    if ui.id == 1:
                                        ui.hidden = True
                                for button in screen.button_list:
                                    if 1 <= button.id <= 50:
                                        button.hidden = True
                                for text in screen.text_list:
                                    if text.id == 1:
                                        text.hidden = True
                            else:
                                for ui in screen.ui_list:
                                    if ui.id == 1:
                                        ui.hidden = False
                                for button in screen.button_list:
                                    if 1 <= button.id <= 50:
                                        button.hidden = False
                                for text in screen.text_list:
                                    if text.id == 1:
                                        text.hidden = False

                    # Afficher la grille
                    if screen.current_screen == "editor":
                        if event.key == pygame.K_LALT:
                            grid_visible = not grid_visible

                    # ECHAP
                    if event.key == pygame.K_ESCAPE:
                        go_back()

                    # Changer de mode
                    # Control : 0, Drag : 1, Build : 2
                    if screen.current_screen == "editor":
                        if event.key == pygame.K_LSHIFT:
                            mode += 1
                            if mode == 3:
                                mode = 0
                            if mode != 0:
                                control_selected_block = None
                            # Changer la texture
                            for button in screen.button_list:
                                if button.id == 2:
                                    match mode:
                                        case 0:
                                            button.set_image("assets/textures/control_mode.png")
                                        case 1:
                                            button.set_image("assets/textures/drag_mode.png")
                                        case 2:
                                            button.set_image("assets/textures/build_mode.png")

                    # SUPPR
                    if event.key == pygame.K_DELETE:
                        # Supprimer un bloc
                        if screen.current_screen == "editor" and control_selected_block is not None:
                            screen.block_list.remove(control_selected_block)
                            control_selected_block = None
                            do_object_moved = True

                        # Supprimer un niveau
                        elif screen.current_screen == "editor_menu" and chosen_level is not None:
                            screen.created_level_list.remove(chosen_level)
                            try:
                                os.remove(chosen_level.path)
                            except FileNotFoundError:
                                print("Fichier introuvable")
                            chosen_level = None
                            reload_play_editor_menus_ui()
                            screen.button_list = button_editor_menu_list
                            screen.ui_list= ui_editor_menu_list
                            screen.text_list = text_editor_menu_list

                
                # Gérer la vitesse de rotation drag
                if screen.current_screen == "editor" or "play":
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
                        elif event.key in (pygame.K_RETURN, pygame.K_ESCAPE):
                            text_entry_selected.click_changed(None) # Désélectionne

                            if screen.current_screen == "editor_menu":
                                chosen_level.save()
                                reload_play_editor_menus_ui()
                                screen.button_list = button_editor_menu_list
                                screen.ui_list= ui_editor_menu_list
                                screen.text_list = text_editor_menu_list

                                for ui in screen.ui_list:
                                    if ui.id == 1:
                                        ui.hidden = False
                                        try:
                                            ui.set_image(chosen_level.overview_path)
                                        except FileNotFoundError:
                                            chosen_level.overview_path = "user/screenshots/default.png"
                                            ui.set_image(chosen_level.overview_path)
                                for b in screen.button_list:
                                    match b.id:
                                        case -2:
                                            b.hidden = False
                                        case -3:
                                            b.hidden = False
                                            b.value = chosen_level.name
                                        case -4:
                                            b.hidden = False
                                            b.value = chosen_level.description

                        else:
                            if len(event.unicode) > 0:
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
    if screen.current_screen == "editor":
        # ---------- Contrôles de blocs ----------

        # Surbrillance control_selected_block
        if control_selected_block is not None and (old_selected_block != control_selected_block or do_object_moved):

            #region Mettre à jour le debug text
            debug_text_list = debug_text_list[:1]  # Reset le text de debug
            debug_text_list.append(Text((10, 44), f"Type: {control_selected_block.type}", 34, "black"))
            debug_text_list.append(Text((10, 10+34*2), f"Coords: {control_selected_block.x, control_selected_block.y}", 34, "black"))
            debug_text_list.append(
                Text((10, 10 + 34 * 3), f"Trigger ID: {control_selected_block.trigger_id}", 34, "black"))
            debug_text_list.append(
                Text((10, 10 + 34 * 4), f"Color: {control_selected_block.color}", 34, "black"))
            debug_text_list.append(
                Text((10, 10 + 34 * 5), f"Direction: {control_selected_block.direction}", 34, "black"))
            debug_text_list.append(
                Text((10, 10 + 34 * 6), f"Antialiased: {control_selected_block.antialiased}", 34, "black"))
            debug_text_list.append(
                Text((10, 10 + 34 * 7), f"Can be rotated: {control_selected_block.can_be_rotated}", 34, "black"))
            debug_text_list.append(
                Text((10, 10 + 34 * 8), f"Size: {control_selected_block.a, control_selected_block.b}", 34, "black"))


            #endregion
            old_selected_block = control_selected_block
            screen.overlay.set_attributes((control_selected_block.x, control_selected_block.y),
                            control_selected_block.direction,
                            (control_selected_block.a, control_selected_block.b))
            is_overlay_reset = False
        else:
            if not is_overlay_reset and control_selected_block is None:
                screen.overlay.set_attributes((0,0), 0, (1,1))
                debug_text_list = debug_text_list[:1] # Reset le text de debug
                is_overlay_reset = True

        # Selection d'un bloc
        for ui in screen.ui_list:
            if ui.id == 2 and ui.hidden: # Seulement si ui edit pas ouverte
                for block in screen.block_list:
                    if not is_mouse_on_button:
                        if left_pressed or right_pressed:
                            if block.is_point_in_block(
                                    screen.get_real_mouse_pos()):
                                if mode == 1 and drag_selected_block is None:
                                    drag_selected_block = block
                                elif mode == 0:
                                    control_selected_block = block
                                    left_pressed = False # Arrêter le clic pour pas glisser
                                    break
                            elif mode == 0: # Si la souris clique en dehors d'un bloc
                                control_selected_block = None
                                old_selected_block = None
    
    if screen.current_screen == "editor":
        # Appliquer le drag
        if drag_selected_block is not None:
            if left_pressed:
                drag_selected_block.set_position(screen.get_real_mouse_pos())
                do_object_moved = True
            if right_pressed:
                drag_selected_block.set_direction(drag_selected_block.direction + rotation_speed)
                do_object_moved = True
    
    # Drag play
    if screen.current_screen == "play":
        
        for block in screen.block_list:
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

    if screen.current_screen == "editor":
        # ------- Placement des blocs dans l'éditeur -----
        #region Placement des blocs
        if not is_mouse_on_button:
            if left_pressed and mode == 2:
                match placing_block:
                    case "Mirror":
                        screen.block_list.append(Mirror(screen.get_real_mouse_pos(placing_help=placing_help), 0))
                    case "Plain Block":
                        screen.block_list.append(PlainBlock(screen.get_real_mouse_pos(placing_help=placing_help), 0))
                    case "Bifacial Mirror":
                        screen.block_list.append(BifacialMirror(screen.get_real_mouse_pos(placing_help=placing_help), 0))
                    case "Laser Generator":
                        screen.block_list.append(LaserGenerator(screen.get_real_mouse_pos(placing_help=placing_help), 0, Color.RED, 0))
                    case "Mirror Cube":
                        screen.block_list.append(MirrorCube(screen.get_real_mouse_pos(placing_help=placing_help), 0))
                    case "Sensor":
                        screen.block_list.append(Sensor(screen.get_real_mouse_pos(placing_help=placing_help), 0, 1))
                    case "Disappearing Block":
                        screen.block_list.append(DisappearingBlock(screen.get_real_mouse_pos(placing_help=placing_help), 0, 1))
                    case "Moving Block":
                        screen.block_list.append(MovingBlock(screen.get_real_mouse_pos(placing_help=placing_help), (0, 0), 0, 1))
                    case "Diamond Medium":
                        screen.block_list.append(DiamondMedium(screen.get_real_mouse_pos(placing_help=placing_help), 0, (100, 100)))
                    case "Glass Medium":
                        screen.block_list.append(GlassMedium(screen.get_real_mouse_pos(placing_help=placing_help), 0, (100, 100)))
                    case "Water Medium":
                        screen.block_list.append(WaterMedium(screen.get_real_mouse_pos(placing_help=placing_help), 0, (100, 100)))
                    case "Custom Medium":
                        screen.block_list.append(OpticalMedium(screen.get_real_mouse_pos(placing_help=placing_help), 0, (100, 100), (255, 20, 20), (1.5, 3e-14), [])) # Valeurs par défaut un peu random mais j'ai pas d'ordre d'idée
                    case "Finish Block":
                        screen.block_list.append(FinishBlock(screen.get_real_mouse_pos(placing_help=placing_help), 0, (120, 120)))
                do_object_moved = True
                left_pressed = False
        #endregion

    # ********** BOUTONS **********
    #region Boutons

    # ---------- Clics boutons ----------

    was_mouse_on_button = is_mouse_on_button
    is_mouse_on_button = False
    for button in screen.button_list:
        if not button.hidden:
            if button.is_point_in_block(
                screen.get_real_mouse_pos()):

                button.mouse_on = True
                is_mouse_on_button = True

                # Animation menu principal (besoin d'activer)
                if screen.current_screen == "main_menu":
                    screen.activated_trigger_list.append(button.id)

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
    if screen.current_screen == "main_menu" and was_mouse_on_button:
        do_object_moved = True

    # Menu play et editor scrolling
    if screen.current_screen in ("play_menu", "editor_menu"):
        if screen.current_screen == "play_menu":
            menu_length = (len(screen.main_level_list) + len(screen.created_level_list) + 2) * 110 + 100 - 900
        else:
            menu_length = (len(screen.created_level_list) + 2) * 110 + 100 - 900
        scroll += wheel * 50
        if scroll > 0:
            scroll = 0
        elif scroll < -menu_length:
            scroll = -menu_length

        if menu_length >= 100:
            # Scrolling bloqué lorsqu'il y a trop peu de niveaux
            for button in screen.button_list:
                if button.id >= 0:
                    button.set_position((button.x, scroll + 100 + 110 * button.id))
                if button.id == -1 and not skip_drag_button:
                    button.set_position((button.x, button.line.start.y - scroll / menu_length * (button.line.end.y-button.line.start.y)))
            skip_drag_button = False
            for text in screen.text_list:
                if text.id >= 0:
                    text.coord = (text.coord[0], scroll + 70 + 110 * text.id)

    # ---------- Mise à jour des textes dans l'interface "EDIT" ----------

    if screen.current_screen == "editor":
        for ui in screen.ui_list:
            if ui.id == 2 and not ui.hidden:
                for text in screen.text_list:
                    for text_button in screen.button_list:
                        for validation_button in screen.button_list:
                            if text_button.id + 1 == text.id \
                              and text_button.id + 1 == validation_button.id \
                              and isinstance(text_button, TextEntryButton):
                                text.update_text(text_button.value)
                                if validation_button.value:
                                    control_selected_block.set_attribute_with_edit_interface(text_button.id, text_button.value)
                                    do_object_moved = True

    # ---------- Mise à jour des textes dans l'interface "editor menu" ----------

    if screen.current_screen == "editor_menu" and chosen_level is not None:
        for text in screen.text_list:
            for button in screen.button_list:
                if button.id == -3 and text.id == -1:
                    text.update_text(button.value)
                    chosen_level.name = button.value
                if button.id == -4 and text.id in (-2,-3,-4,-5):
                    chosen_level.description = button.value
                    if len(button.value) < (-text.id - 1)*80:
                        text.update_text(button.value[(-text.id - 2)*80:])
                    else:
                        text.update_text(button.value[(-text.id - 2)*80:(-text.id - 1)*80])
                if button.id == -5 and text.id == -6:
                    text.update_text(button.value)
                    chosen_level.overview_path = "user/screenshots/" + button.value

    # -------- Info-bulles bouton --------

    for text in screen.text_list:
        if screen.current_screen == "editor":
            if text.id == 2:
                text.hidden = True
                for button in screen.button_list:
                    if button.is_point_in_block(screen.get_real_mouse_pos()):
                        if button.id in (1,3,4,5,6,9,10,11,12,13,14,15,16): # id de boutons build (qui affichent une info-bulle)
                            text.update_text(button.name)
                            text.coord = (screen.get_real_mouse_pos()[0]+20, screen.get_real_mouse_pos()[1]+20)
                            text.hidden = False

    # -------- Events Button --------

    for button in screen.button_list:
        if button.value:
            # Retour arrière (simule un "échap")
            if button.id == -100:
                go_back()
                left_pressed = False
            # ÉDITEUR
            elif screen.current_screen == "editor":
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
                        left_pressed = False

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
                            for ui in screen.ui_list:
                                if ui.id == 2:
                                    ui.hidden = False
                            for b in screen.button_list:
                                if b.id == 100 or b.id in attribute_button_id_list:
                                    b.hidden = False
                                    if b.id % 2 == 1:
                                        b.value = str(attribute_dict[b.id])
                            for t in screen.text_list:
                                if t.id >= 100:
                                    t.hidden = False
                        left_pressed = False

                    case 8: # Bouton save
                        screen.current_level.save()
                        left_pressed = False

                    case 17: # Bouton de Copy-Paste
                        screen.block_list.append(control_selected_block.copy())
                        left_pressed = False
                        
                    case 18: # Ajout salle
                        screen.current_level.room_list.append(Room([], "assets/textures/fond.png"))
                        for text in screen.text_list:
                            if text.id == 1:
                                text.update_text(f"Room {screen.index_current_room+1}/{len(screen.current_level.room_list)}", "white", "black", None, 40, 1)
                        left_pressed = False
                    
                    case 19: # Salle précédente
                        if not screen.index_current_room-1 < 0:
                            do_object_moved = True
                            screen.index_current_room -= 1
                            screen.current_room = screen.current_level.room_list[screen.index_current_room]
                            screen.block_list = screen.current_room.block_list
                            screen.set_background(screen.current_level.room_list[screen.index_current_room].background_path)
                            control_selected_block = None  # Désélectionner le bloc puisqu'on a changé de salle

                            for text in screen.text_list:
                                if text.id == 1:
                                    text.update_text(f"Room {screen.index_current_room+1}/{len(screen.current_level.room_list)}", "white", "black", None, 40, 1)
                        left_pressed = False
                    
                    case 20: # Salle suivante
                        if len(screen.current_level.room_list) > screen.index_current_room+1:
                            do_object_moved = True
                            screen.index_current_room += 1
                            screen.current_room = screen.current_level.room_list[screen.index_current_room]
                            screen.block_list = screen.current_room.block_list
                            screen.set_background(screen.current_level.room_list[screen.index_current_room].background_path)
                            control_selected_block = None  # Désélectionner le bloc puisqu'on a changé de salle

                            for text in screen.text_list:
                                if text.id == 1:
                                    text.update_text(f"Room {screen.index_current_room+1}/{len(screen.current_level.room_list)}", "white", "black", None, 40, 1)
                        left_pressed = False

                    case 21: # Suppr salle actuelle
                        if len(screen.current_level.room_list) > 1:
                            screen.current_level.room_list.pop(screen.index_current_room)
                            if screen.index_current_room == 0:
                                screen.index_current_room += 1
                            else:
                                screen.index_current_room -= 1

                            do_object_moved = True
                            screen.current_room = screen.current_level.room_list[screen.index_current_room]
                            screen.block_list = screen.current_room.block_list
                            screen.set_background(screen.current_level.room_list[screen.index_current_room].background_path)
                            control_selected_block = None  # Désélectionner le bloc puisqu'on a changé de salle

                            for text in screen.text_list:
                                if text.id == 1:
                                    text.update_text(f"Room {screen.index_current_room+1}/{len(screen.current_level.room_list)}", "white", "black", None, 40, 1)
                        left_pressed = False

                    case 22: # Bouton supprimer objet
                        if control_selected_block is not None:
                            screen.block_list.remove(control_selected_block)
                            control_selected_block = None
                            do_object_moved = True
                        left_pressed = False
                        button.value = False
                    
                    case 100:
                        button.value = 0
                        for ui in screen.ui_list:
                            if ui.id == 2:
                                ui.hidden = True
                        for b in screen.button_list:
                            if b.id >= 100:
                                b.hidden = True
                                if b.id % 2 == 1:
                                    b.value = ""
                        for t in screen.text_list:
                            if t.id >= 100:
                                t.hidden = True
                        left_pressed = False
            
            # MENU PRINCIPAL
            elif screen.current_screen == "main_menu":
                match button.id:
                    case 1:
                        screen.change_current_screen("play_menu", ui_play_menu_list, button_play_menu_list, text_play_menu_list, new_background_path="assets/textures/play_menu_background.png")
                        screen.set_caption("Browsing play menus")
                    case 2:
                        screen.change_current_screen("editor_menu", ui_editor_menu_list, button_editor_menu_list, text_editor_menu_list, new_background_path="assets/textures/editor_menu_background.png")
                        screen.set_caption("Browsing editor menus")
                    case 3:
                        ...
                    case 4:
                        ...
                    case 5:
                        running = False

            # MENU JOUER
            elif screen.current_screen in ("play_menu", "editor_menu"):
                match button.id:
                    case button.id if button.id >= 0:
                        if screen.current_screen == "play_menu":
                            if button.id <= len(screen.main_level_list):
                                chosen_level = screen.main_level_list[button.id - 1]
                            else:
                                chosen_level = screen.created_level_list[button.id - 2 - len(screen.main_level_list)]
                        elif button.id != len(screen.created_level_list)+1:
                            chosen_level = screen.created_level_list[button.id - 1]
                        else:
                            screen.created_level_list.append(Level(f"user/created_levels/untitled{button.id}.json"))
                            chosen_level = screen.created_level_list[-1]
                            chosen_level.create("untitled")
                            chosen_level.save()
                            reload_play_editor_menus_ui()
                            screen.button_list = button_editor_menu_list
                            screen.ui_list= ui_editor_menu_list
                            screen.text_list = text_editor_menu_list

                        for ui in screen.ui_list:
                            if ui.id == 1:
                                ui.hidden = False
                                try:
                                    ui.set_image(chosen_level.overview_path)
                                except FileNotFoundError:
                                    chosen_level.overview_path = "user/screenshots/default.png"
                                    ui.set_image(chosen_level.overview_path)
                        for b in screen.button_list:
                            match b.id:
                                case -2:
                                    b.hidden = False
                                case -3:
                                    b.hidden = False
                                    b.value = chosen_level.name
                                case -4:
                                    b.hidden = False
                                    b.value = chosen_level.description
                                case -5:
                                    b.hidden = False
                                    b.value = chosen_level.overview_path[17:]
                                case -6:
                                    b.hidden = False
                        for text in screen.text_list:
                            if text.id == -1:
                                text.update_text(chosen_level.name)
                            if text.id in (-2,-3,-4,-5):
                                if len(chosen_level.description) < (-text.id - 1)*80:
                                    text.update_text(chosen_level.description[(-text.id - 2)*80:])
                                else:
                                    text.update_text(chosen_level.description[(-text.id - 2)*80:(-text.id - 1)*80])
                        screen.update_zone_surfaces()
                    case -1:
                        if button.mouse_on and left_pressed:
                            scroll = ((button.line.start.y - button.y) / (button.line.end.y - button.line.start.y) * menu_length)
                            skip_drag_button = True
                    case -2:
                        for ui in screen.ui_list:
                            if ui.id == 1:
                                ui.hidden = True
                        for b in screen.button_list:
                            if b.id in (-2,-3):
                                b.hidden = True
                        for text in screen.text_list:
                            match text.id:
                                case -1:
                                    text.update_text("No level selected")
                                case -2|-3|-4|-5:
                                    text.update_text("")
                        if screen.current_screen == "play_menu":
                            screen.change_current_screen("play", [], [], [], chosen_level)
                            screen.set_caption("Playing " + screen.current_level.name)
                        else:
                            screen.change_current_screen("editor", ui_editor_list, button_editor_list, text_editor_list, chosen_level)
                            screen.set_caption("Editing " + screen.current_level.name)
                            for text in screen.text_list:
                                if text.id == 1:
                                    text.update_text(f"Room {screen.index_current_room+1}/{len(screen.current_level.room_list)}", "white", "black", None, 40, 1)
                        chosen_level = None
                        button.value = False
                        scroll = 0

                    case -6:
                        screen.created_level_list.remove(chosen_level)
                        try:
                            os.remove(chosen_level.path)
                        except FileNotFoundError:
                            print("Fichier introuvable")
                        chosen_level = None
                        reload_play_editor_menus_ui()
                        screen.button_list = button_editor_menu_list
                        screen.ui_list = ui_editor_menu_list
                        screen.text_list = text_editor_menu_list


    for b in screen.button_list:
        if screen.current_screen == "editor":
            if b.id in (7,17,22):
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
    if screen.current_level is not None:
        if do_object_moved or did_object_moved:
            did_object_moved = do_object_moved # Laisse 1 image supplémentaire actualisée après arrêt de mouvement
            do_object_moved = False
            screen.update_surfaces()

            # ---------- Mise à jour des lasers ----------

            screen.laser_list = [] # Liste réinitialisée

            # Pointeur laser
            for block in screen.block_list:
                if isinstance(block, LaserGenerator):
                    if block.trigger_id in screen.activated_trigger_list:
                        # Intensité lumineuse d'un laser de thérapie photothermique estimée autour des 20 000 W/m²
                        screen.laser_list.append(Laser((block.generator_point.x, block.generator_point.y),
                                                block.direction, block.color, block.sidebc, 20000))

            waiting_lasers = []
            for laser in screen.laser_list:
                previous_laser = laser

                redo = True
                while redo:
                    redo = False

                    added_lasers = previous_laser.test_collision(screen.block_list) # Renvoie liste vide si pas de changement
                    for added_laser in added_lasers:
                        waiting_lasers.append(added_laser)
                    # print(added_lasers)

                    if len(waiting_lasers) != 0:

                        # Si le nouveau laser est le doublon d'un existant,
                        # on l'oublie (pour éviter les crashs ^^)
                        do_same_laser_exist = False
                        for laser2 in screen.laser_list:
                            if laser2 == waiting_lasers[0]:
                                do_same_laser_exist = True

                        # On change la liste ou pas
                        if not do_same_laser_exist:
                            screen.laser_list.append(waiting_lasers[0]) # La liste change
                            redo = True
                            previous_laser = waiting_lasers.pop(0)

            # ---------- Mise à jour des capteurs et blocs activables ----------

            screen.activated_trigger_list = [0] # Liste réinitialisée
            for block in screen.block_list:
                # Capteur
                if isinstance(block, Sensor):
                    block.activated = False

                    for side in block.sides:
                        for laser in screen.laser_list:
                            if side.get_collision_with_line(laser) is not None:
                                block.activated = True
                    
                    block.update_surface()

                    if block.activated:
                        if not block.trigger_id in screen.activated_trigger_list:
                            screen.activated_trigger_list.append(block.trigger_id)            

            for block in screen.block_list:
                # Bloc activable
                if isinstance(block, TriggerableBlock):
                    block.activate(screen.activated_trigger_list)

            if 999 in screen.activated_trigger_list:
                if len(screen.current_level.room_list) > screen.index_current_room+1:
                    do_object_moved = True
                    screen.index_current_room += 1
                    screen.current_room = screen.current_level.room_list[screen.index_current_room]
                    screen.block_list = screen.current_room.block_list
                    screen.set_background(screen.current_level.room_list[screen.index_current_room].background_path)

    #endregion
    # ---------- Rendu ----------
    #region Rendu

    # Fond
    screen.draw()
    
    if screen.current_level is not None:
        # Grille
        if grid_visible:
            screen.draw_grid()

        # Lasers et blocs
        screen.reset_surface()
        for laser in screen.laser_list:
            laser.draw()
        screen.draw_lasers()

        for block in screen.block_list:
            block.draw()

        # Overlay par-dessus que si un bloc est sélectionné
        if control_selected_block is not None:
            screen.overlay.draw()
            # print(overlay.x, overlay.y)

    # UI, puis boutons, puis texte, puis texte de debug, puis bordures
    draw_list = []
    temp_draw_list = screen.ui_list[:] + screen.button_list[:] + screen.text_list[:] + [screen.guy]

    min = 0
    for element in temp_draw_list:
        if element.layer < min:
            min = element.layer

    while len(temp_draw_list) != 0:
        for element in temp_draw_list[:]:
            if element.layer == min:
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
if screen.current_level is not None and screen.current_screen != "play":
    screen.current_level.save()
pygame.quit()
if screen.drpc is not None:
    screen.drpc.close()
