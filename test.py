import pygame
import time

# Initialize with a larger buffer to prevent crackling/stuttering
pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=4096)

pygame.mixer.music.load("adhan.mp3")
pygame.mixer.music.play()

while pygame.mixer.music.get_busy():
    time.sleep(0.1)

pygame.mixer.quit()
