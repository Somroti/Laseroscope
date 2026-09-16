""" Laser Arcade"""
import pygame

# Init
pygame.init()

screen = pygame.display.set_mode((800, 600))
clock = pygame.time.Clock()
running = True

# Pygame tres basique lol
while running:

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False


    clock.tick(60)

pygame.quit()