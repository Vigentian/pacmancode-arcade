from constants import *

# Definition of the main mode class, which ghosts use to manage their main mode
class MainMode:
    # Init method: takes an optional level argument
    def __init__(self, level=0):
        self.timer = 0
        self.level = level
        self.timesModeChanged = 0
        self.scatter()

    # Update method: updates the mode based on change in time
    def update(self, dt):
        self.timer += dt
        if self.timer >= self.time:
            if self.mode is SCATTER:
                self.chase()
                self.timesModeChanged += 1
            elif self.mode is CHASE:
                self.scatter()
                self.timesModeChanged += 1

    # Scatter method: sets a scatter period for a variable length of time
    def scatter(self):
        self.mode = SCATTER
        if self.timesModeChanged % 2 == 0:
            if self.level > len(MODETIMESTABLE) - 1:
                self.time = MODETIMESTABLE[len(MODETIMESTABLE) - 1][self.timesModeChanged]
            else:
                self.time = MODETIMESTABLE[self.level][self.timesModeChanged]
        else:
            self.time = 7
        self.timer = 0

    # Chase method: sets a chase period for a variable length of time
    def chase(self):
        self.mode = CHASE
        if self.timesModeChanged % 2 == 1:
            if self.level > len(MODETIMESTABLE) - 1:
                self.time = MODETIMESTABLE[len(MODETIMESTABLE) - 1][self.timesModeChanged]
            else:
                self.time = MODETIMESTABLE[self.level][self.timesModeChanged]
        else:
            self.time = 20
        self.timer = 0

# Definition of the mode controller class, which ghosts use to manage their modes
class ModeController:
    # Init method: takes an entity and optional level
    def __init__(self, entity, level=0):
        self.level = level
        self.timer = 0
        self.time = None
        self.mainmode = MainMode(self.level)
        self.current = self.mainmode.mode
        self.entity = entity

    # Update method: handles all mode changes, some based on change in time
    def update(self, dt):
        if self.current is FRIGHTENED:
            self.timer += dt
            if self.timer >= self.time:
                self.time = None
                self.entity.normalMode(self.level)
                self.current = self.mainmode.mode
        else:
            self.mainmode.update(dt)
            if self.current in [SCATTER, CHASE]:
                if self.current is not self.mainmode.mode:
                    self.entity.reverseDirection()
                self.current = self.mainmode.mode
            if self.current is SPAWN:
                if self.entity.node == self.entity.spawnNode:
                    self.entity.normalMode(self.level)
                    self.current = self.mainmode.mode

    # Set spawn mode method
    def setSpawnMode(self):
        if self.current is FRIGHTENED:
            self.current = SPAWN

    # Set fright mode method
    def setFrightMode(self):
        if self.current in [SCATTER, CHASE]:
            self.timer = 0
            if self.level > len(GHOSTFRIGHTTIMETABLE) - 1:
                self.time = GHOSTFRIGHTTIMETABLE[len(GHOSTFRIGHTTIMETABLE) - 1]
            else:
                self.time = GHOSTFRIGHTTIMETABLE[self.level]
            if self.time > 0:
                self.current = FRIGHTENED
        elif self.current is FRIGHTENED:
            self.timer = 0