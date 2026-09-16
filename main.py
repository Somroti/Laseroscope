""" Laser Arcade """
import pygame
from objects.grid import Grid
from objects.block import Block
from objects.sound import Sound

# Initialisation
pygame.init()

# Fenêtre
WIDTH, HEIGHT = 854, 480 # La fenetre commence petite pour pas prendre tout l'ecran
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("Sheepism Studio")

music1 = Sound("assets\\sounds\\music.mp3") # Rickroll
music2 = Sound("assets\\sounds\\music2.mp3") # Truc Michael Jackson

# Horloge
clock = pygame.time.Clock()

# Boucle principale
running = True

# Pour ajouter un block: ajouter Block((coords),"chemindelimage") dans la liste Grid

grid = Grid(25, 15, "assets\\textures\\fond.png",
             [Block((0,0),"assets\\textures\\image.png"),
              Block((4,2),"assets\\textures\\image.png"),
              Block((5,2),"assets\\textures\\image.png"),])

# Boucle principale
while running:
    # Delta time en secondes (aled c de la physique)
    dt = clock.tick(60) / 1000.0

    # Événements
    for event in pygame.event.get():
        if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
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
    screen.blit(grid.background, (0,0))
    for cell in grid.content:
        screen.blit(cell.texture, (cell.gx * grid.size + grid.edge, cell.gy * grid.size + grid.edge))
    pygame.display.flip()

# Nettoyage
pygame.quit()