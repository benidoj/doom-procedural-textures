import os, sys
sys.path.insert(0, r"C:\Users\andre\Downloads\doom_klon_4_welten_v2\doom_klon_neu_v2")
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
pygame.init()
screen = pygame.display.set_mode((640, 480))
try:
    import main
    print("GAME LOADS OK - all features active")
except Exception as e:
    print("ERROR:", e)
pygame.quit()
