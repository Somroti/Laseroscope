""" Teste le bon fonctionnement du jeu """
from math import isclose
import sys
import os

# Le fichier s'exécute comme s'il était dans /src/...
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src/"))

# ... pour pouvoir importer ceci.

from objects.block import Block
from objects.laser import Laser
from objects.geometry import Line
from objects.block_types import *
from objects.misc import Color, is_direction_superior

# Test fonction is_direction_superior
assert not is_direction_superior(10, 60)
assert is_direction_superior(10, 350)
assert not is_direction_superior(350, 3)

# Coins des blocs corrects
block1 = Block((500,500), 0, None, (200,40))
assert block1.pointa.x == 600
assert block1.pointa.y == 480
assert block1.pointb.x == 600
assert block1.pointb.y == 520
assert block1.pointc.x == 400
assert block1.pointc.y == 520
assert block1.pointd.x == 400
assert block1.pointd.y == 480

block2 = Block((500,400), 225, None, (200 ** 0.5, 200 ** 0.5))
assert block2.pointa.x == 500
assert block2.pointa.y == 410
assert block2.pointb.x == 490
assert block2.pointb.y == 400
assert block2.pointc.x == 500
assert block2.pointc.y == 390
assert block2.pointd.x == 510
assert block2.pointd.y == 400

block3 = Block((675,685), 135, None, (141.4213562373095, 42.4264068711929))
assert block3.pointa.x == 610
assert block3.pointa.y == 650
assert block3.pointb.x == 640
assert block3.pointb.y == 620
assert block3.pointc.x == 740
assert block3.pointc.y == 720
assert block3.pointd.x == 710
assert block3.pointd.y == 750

block4 = Block((900,-140), 4.2027940338281, None, (286.4948863665289, 162.700608669318))
assert block4.pointa.x == 1036.9003311191973
assert block4.pointa.y == -231.62969678733157
assert block4.pointb.x == 1048.8241431580807
assert block4.pointb.y == -69.36660558101954
assert block4.pointc.x == 763.0996688808025
assert block4.pointc.y == -48.37030321266852
assert block4.pointd.x == 751.1758568419191
assert block4.pointd.y == -210.63339441898054

# Points de collitions potentiels corrects
block_list = [block1, block2, block3]
laser1 = Laser((0,0), 44, )
laser_collision_points, _, _ = laser1.get_collision_points_in_zone(block_list)
assert laser_collision_points[0].x == 502.1581628996785
assert laser_collision_points[0].y == 520
assert laser_collision_points[1].x == 463.5306119073955
assert laser_collision_points[1].y == 480
assert laser_collision_points[2].x == 619.0033090952229
assert laser_collision_points[2].y == 640.9966909047771
assert laser_collision_points[3].x == 717.2578026024012
assert laser_collision_points[3].y == 742.7421973975989

# Calcul d'direction des lignes corrects
line1 = Line(None, 10, True)
assert line1.direction == 0
line2 = Line(0, 0, False)
assert line2.direction == 270
line3 = Line(1, 0, True)
assert line3.direction == 45
line4 = Line(-0.5, 0, False)
assert line4.direction == 296.565051177078
line5 = Line(1000, 0, False)
assert line5.direction == 180.0572957604145

assert laser1.direction == 44

assert block1.sideab.direction == 0
assert block1.sidebc.direction == 270
assert block1.sidecd.direction == 180
assert block1.sideda.direction == 90

assert block2.sideab.direction == 225
assert block2.sidebc.direction == 135
assert block2.sidecd.direction == 45
assert block2.sideda.direction == 315

# Calcul des coefficients directeurs corrects
line6 = Line(None, None, True)
line6.set_slope_from_direction(45)
assert isclose(1, line6.slope)

# Réflexion correcte
laser_list = [Laser((350,70), 16)]
block_list = [Mirror((500,500), 45)]
new_laser = laser_list[0].test_collision(block_list)[0]
assert new_laser.direction == 254

laser_list = [Laser((0,0), 20)]
block_list = [Mirror((200,500), 15)]
new_laser = laser_list[0].test_collision(block_list)[0]
assert new_laser.direction == 190

laser_list = [Laser((0,0), 80)]
block_list = [Mirror((550,100), 90)]
new_laser = laser_list[0].test_collision(block_list)[0]
assert new_laser.direction == 280

# Réflexion 2 miroirs correcte

# Générateur laser
def laser_collision(block_list: list[Block]) -> list[Laser]:
    """ Teste les collisions laser """
    laser_list = [] # Liste réinitialisée

        # Pointeur laser
    for block in block_list:
        if isinstance(block, LaserGenerator):
            # Intensité lumineuse d'un laser de thérapie photothermique estimée autour des 20 000 W/m²
            laser_list.append(Laser((block.generator_point.x, block.generator_point.y), block.direction, block.color, block.sidebc, 20000))

    waiting_lasers = []
    for laser in laser_list:
        previous_laser = laser

        redo = True
        while redo:
            redo = False

            added_lasers = previous_laser.test_collision(block_list) # Renvoie liste vide si pas de changement
            for added_laser in added_lasers:
                waiting_lasers.append(added_laser)
                # print(added_laser.direction)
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

    return laser_list

block_list = [Mirror((942.3333333333334, 722.9166666666666), 250),
              Mirror((1209.0, 681.25), 55),
              LaserGenerator((1094.4166666666667, 495.8333333333333), 20, Color.RED, 0)
              ]
laser_list = laser_collision(block_list)

assert laser_list[0].direction == 20
assert laser_list[1].direction == 270
assert laser_list[2].direction == 50

# Test réfraction
block_list = [LaserGenerator((500, 400), 45, Color.BLUE, 0),
              DiamondMedium((1600,900),0,"assets/textures/image.png",(1000,1000))
              ]
laser_list = laser_collision(block_list)

assert laser_list[0].direction == 45
assert laser_list[1].direction == 315
# print(laser_list[2].direction)
assert laser_list[2].direction == 73.13463347005134

print("Test OK")
