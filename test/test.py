""" Teste le bon fonctionnement du jeu """
import sys
import os

# Le fichier s'exécute comme s'il était dans /src/...
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src/"))

# ... pour pouvoir importer ceci.
from objects.block import Block
from objects.laser import Laser
from objects.line import Point, Line

block1 = Block((500,500), 45, None, (200,40))
assert block1.pointa.x == 584.8528137423857
assert block1.pointa.y == 556.5685424949238
assert block1.pointb.x == 556.5685424949238
assert block1.pointb.y == 584.8528137423857
assert block1.pointc.x == 415.1471862576143
assert block1.pointc.y == 443.4314575050762
assert block1.pointd.x == 443.4314575050762
assert block1.pointd.y == 415.1471862576143

block2 = Block((400,500), 85, None, (200,40))
assert block2.pointa.x == 428.6394682366007
assert block2.pointa.y == 597.8763549542214
assert block2.pointb.x == 388.79168031293085
assert block2.pointb.y == 601.3625846641277
assert block2.pointc.x == 371.3605317633992
assert block2.pointc.y == 402.1236450457785
assert block2.pointd.x == 411.20831968706904
assert block2.pointd.y == 398.6374153358722

block3 = Block((500,400), 248, None, (200,40))
assert block3.pointa.x == 443.99566356707305
assert block3.pointa.y == 314.77374641163954
assert block3.pointb.x == 481.08301774974456
assert block3.pointb.y == 299.78948267500306
assert block3.pointc.x == 556.0043364329271
assert block3.pointc.y == 485.2262535883605
assert block3.pointd.x == 518.9169822502556
assert block3.pointd.y == 500.210517324997

block_list = [block1, block2, block3]
laser = Laser((0,0), 44)
laser_collision_points, _ = laser.get_collision_points_in_zone(block_list)
assert laser_collision_points[0].x == 560.7488861768666
assert laser_collision_points[0].y == 580.6724700604431
assert laser_collision_points[1].x == 421.7960488949158
assert laser_collision_points[1].y == 436.7825948677746
assert laser_collision_points[2].x == 387.0045746640578
assert laser_collision_points[2].y == 400.75496864025774
assert laser_collision_points[3].x == 413.82328024146614
assert laser_collision_points[3].y == 428.52655124228824

line1 = Line(None, 10, True)
assert line1.angle == 0
line2 = Line(0, 0, False)
assert line2.angle == 270
line3 = Line(-1, 0, True)
assert line3.angle == 45
line4 = Line(0.5, 0, False)
assert line4.angle == 296.565051177078
line5 = Line(-1000, 0, False)
assert line5.angle == 180.0572957604145


assert laser.angle == 44
assert block1.sideab.angle == 225
assert block1.sidebc.angle == 315
assert block1.sidecd.angle == 45
assert block1.sideda.angle == 135

print("Test OK")
