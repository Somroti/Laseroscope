""" Jeu NSI """
import pygame
from objects.grid import Grid
from objects.block import Block
from objects.sound import Sound
from objects.laser import Laser

# Initialisation
pygame.init()

music1 = Sound("assets/sounds/music.mp3") # Rickroll&
music2 = Sound("assets/sounds/music2.mp3") # Truc Michael Jackson
laser_list = [Laser((10,10), 50),
              Laser((900,300), 290),
              Laser((546,86), 0),
              Laser((996,514), 90)]

# Horloge
clock = pygame.time.Clock()

# Boucle principale
running = True

# Pour ajouter un block: ajouter Block((coords),"chemindelimage") dans la liste Grid

grid = Grid(25, 15, "assets/textures/fond.png",
             [Block((0,0),"assets/textures/image.png"),
              Block((4,2),"assets/textures/image.png"),
              Block((5,2),"assets/textures/image.png"),])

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

    # Rendu
    grid.draw()
    for cell in grid.content:
        cell.draw()
    for laser in laser_list:
        laser.draw()
           
    pygame.display.flip()

# Nettoyage
pygame.quit()