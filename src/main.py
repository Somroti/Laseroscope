""" Jeu NSI """
import pygame
from objects.block import Block
from objects.sound import Sound
from objects.laser import Laser

def test(bloc: Block):
    laser_list.append(Laser((bloc.pointa.x, bloc.pointa.y), (-bloc.angle + 135) % 360))
    laser_list.append(Laser((bloc.pointb.x, bloc.pointb.y), (-bloc.angle + 45) % 360))
    laser_list.append(Laser((bloc.pointc.x, bloc.pointc.y), (-bloc.angle + 315) % 360))
    laser_list.append(Laser((bloc.pointd.x, bloc.pointd.y), (-bloc.angle + 225) % 360))
    #laser_list.append(Laser((bloc.drawing_point.x, bloc.drawing_point.y), (10) % 360))


# Initialisation
pygame.init()

music1 = Sound("assets/sounds/music.mp3") # Rickroll&
music2 = Sound("assets/sounds/music2.mp3") # Truc Michael Jackson
laser_list = [Laser((0,0), 44)]
block_list = [
    Block((500,500), 45, "assets/textures/image.png", (200,40)),
    Block((400,500), 85, "assets/textures/image.png", (200,40)),
    Block((500,400), 248, "assets/textures/image.png", (200,40)),
    ]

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

        # Detections des touches de musique
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_1:
                music1.play(10)
            if event.key == pygame.K_2:
                music1.stop()
            if event.key == pygame.K_3:
                music2.play()
            if event.key == pygame.K_4:
                music2.stop()

    # Application des collisions
    for laser in laser_list:
        laser.test_collision(block_list)

    # Rendu
    for block in block_list:
        block.draw()
    for laser in laser_list:
        laser.draw()
    pygame.display.flip()

# Nettoyage
pygame.quit()