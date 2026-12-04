import pygame

# Definition of the Pause class, which handles pausing the game
class Pause:
    # Init method
    def __init__(self, paused=False):
        self.paused = paused
        self.playerPaused = False
        self.timer = 0
        self.pauseTime = None
        self.func = None

    # Update method: used for timed pauses based on change in time
    def update(self, dt):
        if self.pauseTime is not None:
            self.timer += dt
            if self.timer >= self.pauseTime:
                self.timer = 0
                self.paused = False
                pygame.mixer.music.unpause()
                self.pauseTime = None
                return self.func
        return None
    
    # Set pause method
    def setPause(self, playerPaused=False, pauseTime=None, func=None):
        self.playerPaused = playerPaused
        self.timer = 0
        self.func = func
        self.pauseTime = pauseTime
        self.flip()

    # Flip method: flip the state of the pause
    def flip(self):
        self.paused = not self.paused
        if self.paused:
            pygame.mixer.music.pause()
        else:
            pygame.mixer.music.unpause()