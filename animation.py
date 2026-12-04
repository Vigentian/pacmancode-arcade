from constants import *

# Definition of the Animator class for sprite animations
class Animator:
    # Init method: takes a list of frames, animation speed, and whether to loop
    def __init__(self, frames=[], speed=20, loop=True):
        self.frames = frames
        self.current_frame = 0
        self.speed = speed
        self.loop = loop
        self.dt = 0
        self.finished = False

    # Reset method: reset the animation to the beginning
    def reset(self):
        self.current_frame = 0
        self.finished = False

    # Update method: update the animation based on change in time
    def update(self, dt):
        if not self.finished:
            self.nextFrame(dt)
        if self.current_frame == len(self.frames):
            if self.loop:
                self.current_frame = 0
            else:
                self.finished = True
                self.current_frame -= 1
        return self.frames[self.current_frame]
    
    # Next frame method: change the current frame based on change in time
    def nextFrame(self, dt):
        self.dt += dt
        if self.dt >= (1.0 / self.speed):
            self.current_frame += 1
            self.dt = 0